"""One allowlisted synthetic read path for REST and bounded GraphQL queries."""

import json
from typing import Annotated

from fastapi import HTTPException
from graphql import (
    FieldNode,
    GraphQLError,
    OperationDefinitionNode,
    OperationType,
    build_schema,
    execute_sync,
    parse,
    validate,
)
from pydantic import Field, ValidationError

from reference_implementation import engine

from .registry import Identifier, Input

Value = Annotated[str, Field(max_length=120)] | Annotated[int, Field(ge=-(2**63), lt=2**63)]


class Query(Input):
    metric: Identifier
    grain: Identifier = "aircraft"
    filters: dict[Identifier, Value] = Field(default_factory=dict, max_length=10)
    limit: int = Field(default=100, ge=1, le=500)
    version: str | None = Field(default=None, min_length=1, max_length=64)


def truth(truth_id):
    try:
        return engine.truth(truth_id)
    except ValueError:
        raise HTTPException(404, "Unknown synthetic definition") from None


def semantic(path, query):
    if query.version is not None and query.version != truth(query.metric)["version"]:
        raise HTTPException(409, "The synthetic metric version changed")
    try:
        return engine.semantic(**query.model_dump(exclude={"version"}), path=path)
    except ValueError as error:
        raise HTTPException(400, str(error)) from None


class GraphRequest(Input):
    query: str = Field(min_length=1, max_length=4096)
    variables: dict | None = None
    operationName: str | None = Field(default=None, max_length=100)


SDL = """
type Query {
  truth(id: ID!): Truth!
  semantic(metric: String!, grain: String! = "aircraft", limit: Int! = 50, version: String): Result!
}
type Truth {
  id: ID! version: String! status: String! definition: String! unit: String!
  grains: [String!]! filters: [String!]! evidence: [String!]!
}
type Result {
  metric: String! version: String! grain: String! unit: String! snapshot: String!
  synthetic: Boolean! truncated: Boolean! rows: [Row!]!
}
type Row { member: String value: Float }
"""
SCHEMA = build_schema(SDL)


def graphql(path, request):
    # One operation, no fragments, introspection or directives. Each root runs at most once.
    document = parse(request.query, max_tokens=200)
    operation = document.definitions[0]
    if (
        len(document.definitions) != 1
        or not isinstance(operation, OperationDefinitionNode)
        or operation.operation != OperationType.QUERY
    ):
        raise GraphQLError("Send one read-only query")
    roots = set()
    fields = 0

    def walk(group, depth=1):
        nonlocal fields
        for node in group.selections:
            fields += 1
            if (
                not isinstance(node, FieldNode)
                or node.directives
                or node.name.value.startswith("__")
                or depth > 3
                or fields > 32
            ):
                raise GraphQLError("Use at most 32 fields, depth 3 and no introspection or fragments")
            if depth == 1:
                if node.name.value in roots:
                    raise GraphQLError("Repeat root fields in separate requests")
                roots.add(node.name.value)
            if node.selection_set:
                walk(node.selection_set, depth + 1)

    walk(operation.selection_set)
    if validate(SCHEMA, document, max_errors=2):
        raise GraphQLError("Invalid synthetic query")

    def metric(info, **kwargs):
        q = Query(**kwargs)
        if q.limit > 100:
            raise GraphQLError("The GraphQL limit is 100 rows")
        return semantic(path, q)

    result = execute_sync(
        SCHEMA,
        document,
        root_value={"truth": lambda info, id: truth(id), "semantic": metric},
        variable_values=request.variables,
        operation_name=request.operationName,
    )
    if result.errors:
        cause = result.errors[0].original_error
        if isinstance(cause, HTTPException):
            raise GraphQLError(cause.detail)
        if cause and not isinstance(cause, (ValidationError, GraphQLError)):
            raise cause
        raise GraphQLError("Check the operation name, inputs and row limit (1 to 100)")
    if len(json.dumps(result.data)) > 100_000:
        raise GraphQLError("Reduce the query result")
    return {"data": result.data}
