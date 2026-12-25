"""Read a saved receiver decision from a trusted local store."""
from __future__ import annotations

import re
import sqlite3
from contextlib import closing
from hashlib import sha256
from pathlib import Path


def _check_hex(value: str, length: int) -> None:
    if not isinstance(value, str) or re.fullmatch(r"[0-9a-f]{%d}" % length, value) is None:
        raise ValueError(f"expected {length} lowercase hex digits")


def lookup(db: Path, request_id: str, expected_digest: str) -> dict | None:
    _check_hex(request_id, 32)
    _check_hex(expected_digest, 64)
    path = db.resolve()
    path.relative_to(Path.cwd())

    # Even mode=ro can create or modify WAL shared memory.
    with path.open("rb") as source:
        header = source.read(20)
    if 2 in header[18:20]:
        raise ValueError("WAL requires shared memory")

    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=30)) as conn:
        conn.execute("PRAGMA query_only = ON")
        with conn:
            conn.execute("BEGIN")
            receipt = conn.execute(
                "SELECT sha256, status, commit_id FROM receipts WHERE request_id = ?",
                (request_id,),
            ).fetchone()
            report = conn.execute(
                "SELECT body FROM reports WHERE request_id = ?", (request_id,)
            ).fetchone()

    if receipt is None:
        if report is not None:
            raise ValueError("report without receipt")
        return None

    digest, status, commit_id = receipt
    if digest != expected_digest:
        raise ValueError("request digest mismatch")
    _check_hex(commit_id, 32)
    if status == "APPLIED":
        if report is None or not isinstance(report[0], bytes):
            raise ValueError("missing or invalid report")
        body = report[0]
        if not 0 < len(body) <= 2**20 or sha256(body).hexdigest() != digest:
            raise ValueError("corrupt report")
    elif status != "DECLINED" or report is not None:
        raise ValueError("inconsistent decision")

    return dict(request_id=request_id, sha256=digest, status=status,
                effects=int(report is not None), commit_id=commit_id)
