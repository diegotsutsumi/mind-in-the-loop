"""DuckDB access. Only the runtime process imports this module: DuckDB allows one read-write process per file."""
from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Sequence

import duckdb

from . import paths


class Database:
    def __init__(self, path: Path, schema: str):
        self.path = path
        paths.ensure_private_dir(path.parent)
        self._conn = duckdb.connect(str(path))
        for statement in filter(None, (s.strip() for s in schema.split(";"))):
            self._conn.execute(statement)
        path.chmod(0o600)
        self._depth = 0

    def close(self) -> None:
        self._conn.close()

    @contextmanager
    def transaction(self) -> Iterator[Database]:
        if self._depth:
            self._depth += 1
            try:
                yield self
            finally:
                self._depth -= 1
            return
        self._conn.begin()
        self._depth = 1
        try:
            yield self
            self._conn.commit()
        except BaseException:
            self._conn.rollback()
            raise
        finally:
            self._depth = 0

    def execute(self, sql: str, params: Sequence[Any] = ()) -> None:
        self._conn.execute(sql, list(params))

    def rows(self, sql: str, params: Sequence[Any] = ()) -> List[Dict[str, Any]]:
        cursor = self._conn.execute(sql, list(params))
        columns = [d[0] for d in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]

    def one(self, sql: str, params: Sequence[Any] = ()) -> Optional[Dict[str, Any]]:
        found = self.rows(sql, params)
        return found[0] if found else None

    def value(self, sql: str, params: Sequence[Any] = ()) -> Any:
        row = self._conn.execute(sql, list(params)).fetchone()
        return row[0] if row else None


def marks(values: Sequence[Any]) -> str:
    return ",".join("?" * len(values))
