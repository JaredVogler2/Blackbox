# Architecture and boundary
```mermaid
flowchart TD
  S[Authorized SQL / context / MCP metadata] --> I[Incremental ingestion]
  I --> E[Evidence catalog + ontology]
  E --> T[Candidate truth registry]
  T --> R[Reconciliation + human review]
  R --> P[Versioned approved truth contracts]
  P --> X[Permission-aware execution engine]
  X --> A[REST / OpenAPI]
  X --> M[Truth MCP]
  X --> G[Bounded graph and analytics]
  A --> C[Consumer apps]
  M --> C
  G --> C
```
Reference implements a synthetic vertical slice: SQLite seed, five contracts, allowlisted execution, simple SQL AST inventory, REST/OpenAPI, MCP wrappers, dependency traversal, revisioned candidate reviews and local dashboard. Candidate review records cannot publish. Production needs persistent shared storage, access policy and user identity, trusted template compilation, dialect adapters, incremental catalog, actual LLM evidence extraction, reconciliation and release workflow, runtime configuration and benchmark results. Entity and lineage graphs are separate logical graphs. The reference graph is operational only; build lineage in phase 19. No real corporate schema or results are claimed.
