"""Text-only approvals, independent of executable demo contracts and the source DB."""

import hashlib
import json
import sqlite3
from contextlib import closing, contextmanager
from datetime import UTC, datetime
from typing import Annotated, Literal
from uuid import uuid4

from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, Field

SITE = "FGI"
Role = Literal["viewer", "mechanic", "lead", "manager", "support", "reviewer", "admin"]
Identifier = Annotated[str, Field(pattern=r"^[a-zA-Z0-9_.-]{1,120}$")]
Term = Annotated[str, Field(min_length=1, max_length=260)]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)


class Draft(Input):
    truth_id: Identifier
    version: str = Field(pattern=r"^[a-zA-Z0-9._-]{1,64}$")
    definition: str = Field(min_length=1, max_length=2000)
    evidence: str = Field(min_length=1, max_length=500)
    title: str | None = Field(default=None, min_length=1, max_length=160)
    roles: list[Role] = Field(default_factory=lambda: ["admin"], min_length=1, max_length=7)
    aliases: list[Term] = Field(default_factory=list, max_length=30)
    entities: list[Term] = Field(default_factory=list, max_length=30)

    def entry(self):
        return {
            "id": self.truth_id,
            "version": self.version,
            "title": self.title or self.truth_id,
            "text": self.definition,
            "roles": self.roles,
            "entities": self.entities,
            "aliases": self.aliases,
            "status": "published",
        }


class Publish(Input):
    digest: str = Field(pattern=r"^[0-9a-f]{64}$")


class Review(Publish):
    decision: Literal["approve", "reject"]


DDL = """
CREATE TABLE IF NOT EXISTS drafts (
    id TEXT PRIMARY KEY, truth_id TEXT NOT NULL, version TEXT NOT NULL,
    body TEXT NOT NULL, digest TEXT NOT NULL, baseline TEXT,
    UNIQUE(truth_id, version)
);
CREATE TABLE IF NOT EXISTS audit (
    seq INTEGER PRIMARY KEY, draft_id TEXT NOT NULL REFERENCES drafts(id),
    status TEXT NOT NULL, role TEXT NOT NULL, digest TEXT NOT NULL,
    at TEXT NOT NULL, traceparent TEXT NOT NULL, UNIQUE(draft_id, status)
);
CREATE TABLE IF NOT EXISTS active (
    truth_id TEXT PRIMARY KEY, draft_id TEXT UNIQUE NOT NULL REFERENCES drafts(id)
);
CREATE TABLE IF NOT EXISTS events (
    seq INTEGER PRIMARY KEY, draft_id TEXT NOT NULL UNIQUE REFERENCES drafts(id),
    body TEXT NOT NULL
);
"""


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def active(c, truth_id):
    row = c.execute("SELECT draft_id FROM active WHERE truth_id=?", (truth_id,)).fetchone()
    return row[0] if row else None


def verified(row):
    if (
        row["digest"] != row["audit_digest"]
        or hashlib.sha256(row["body"].encode()).hexdigest() != row["digest"]
    ):
        raise HTTPException(503, "Draft integrity check failed")
    return Draft.model_validate_json(row["body"])


def current(c, draft_id):
    row = c.execute(
        """
        SELECT d.*, a.status, a.digest AS audit_digest FROM drafts d JOIN audit a ON a.draft_id=d.id
        WHERE d.id=? ORDER BY a.seq DESC LIMIT 1
    """,
        (draft_id,),
    ).fetchone()
    if not row:
        raise HTTPException(404, "Unknown draft")
    return dict(
        id=draft_id,
        status=row["status"],
        digest=row["digest"],
        baseline=row["baseline"],
        **verified(row).model_dump(),
    )


def release(c):
    # Abort the publication transaction before an export could exceed FOCUS limits.
    count, size = c.execute("""
        SELECT COUNT(*), COALESCE(SUM(length(CAST(d.body AS BLOB))), 0)
        FROM active a JOIN drafts d ON a.draft_id=d.id
    """).fetchone()
    if count > 2000 or size > 4_000_000:
        raise HTTPException(409, "Knowledge release exceeds the FOCUS size limit")
    rows = c.execute("""
        SELECT d.body, d.digest, p.digest AS audit_digest FROM active a
        JOIN drafts d ON a.draft_id=d.id
        LEFT JOIN audit p ON d.id=p.draft_id AND p.status='published'
        ORDER BY a.truth_id
    """)
    result = {
        "format": "focus.knowledge.v1",
        "site": SITE,
        "definitions": [verified(r).entry() for r in rows],
    }
    if len(canonical(result).encode()) > 4_000_000:
        raise HTTPException(409, "Knowledge release exceeds the FOCUS size limit")
    return result


class Registry:
    def __init__(self, path):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        with self.session() as c:
            c.executescript(DDL)

    @contextmanager
    def session(self, write=False):
        with closing(sqlite3.connect(self.path, timeout=3)) as c, c:
            c.row_factory = sqlite3.Row
            c.execute("PRAGMA foreign_keys=ON")
            c.execute("BEGIN IMMEDIATE" if write else "BEGIN")
            yield c

    def get(self, draft_id):
        with self.session() as c:
            return current(c, draft_id)

    def export(self):
        with self.session() as c:
            return release(c)

    def page(self, events, after, limit):
        query = (
            "SELECT seq, body FROM events WHERE seq>? ORDER BY seq LIMIT ?"
            if events
            else "SELECT * FROM audit WHERE seq>? ORDER BY seq LIMIT ?"
        )
        with self.session() as c:
            rows = c.execute(query, (after, limit + 1)).fetchall()
        data = [json.loads(r["body"]) if events else dict(r) for r in rows[:limit]]
        return {
            "data": data,
            "meta": {"next": rows[len(data) - 1]["seq"] if data else after, "more": len(rows) > limit},
        }

    def create(self, draft, trace):
        draft_id = uuid4().hex
        body = canonical(draft.model_dump())
        digest = hashlib.sha256(body.encode()).hexdigest()
        with self.session(write=True) as c:
            try:
                c.execute(
                    "INSERT INTO drafts VALUES(?,?,?,?,?,?)",
                    (draft_id, draft.truth_id, draft.version, body, digest, active(c, draft.truth_id)),
                )
            except sqlite3.IntegrityError:
                raise HTTPException(
                    409, "Version exists. Submit corrections under a new version."
                ) from None
            self._audit(c, draft_id, "draft", "draft", digest, trace)
            return current(c, draft_id)

    def transition(self, draft_id, decision, trace):
        with self.session(write=True) as c:
            saved = current(c, draft_id)
            review = isinstance(decision, Review)
            expected = "draft" if review else "approved"
            if saved["status"] != expected or saved["digest"] != decision.digest:
                raise HTTPException(409, "Wrong status or digest. Reload the draft.")
            truth_id = saved["truth_id"]
            if review:
                status = "approved" if decision.decision == "approve" else "rejected"
                self._audit(c, draft_id, status, "review", decision.digest, trace)
            else:
                if active(c, truth_id) != saved["baseline"]:
                    raise HTTPException(409, "Another release superseded this draft. Start a new version.")
                at = self._audit(c, draft_id, "published", "publish", decision.digest, trace)
                c.execute(
                    """INSERT INTO active VALUES(?,?) ON CONFLICT(truth_id)
                             DO UPDATE SET draft_id=excluded.draft_id""",
                    (truth_id, draft_id),
                )
                release(c)
                event = {
                    "specversion": "1.0",
                    "source": "urn:blackbox:synthetic:fgi",
                    "id": draft_id,
                    "type": "blackbox.knowledge.published.v1",
                    "subject": "knowledge:" + truth_id,
                    "time": at,
                    "datacontenttype": "application/json",
                    "traceparent": trace,
                    "data": {
                        "site": SITE,
                        "truth_id": truth_id,
                        "version": saved["version"],
                        "digest": decision.digest,
                        "synthetic": True,
                    },
                }
                c.execute("INSERT INTO events(draft_id, body) VALUES(?,?)", (draft_id, canonical(event)))
            return current(c, draft_id)

    @staticmethod
    def _audit(c, key, status, role, digest, trace):
        at = datetime.now(UTC).isoformat()
        c.execute(
            "INSERT INTO audit(draft_id,status,role,digest,at,traceparent) VALUES(?,?,?,?,?,?)",
            (key, status, role, digest, at, trace),
        )
        return at
