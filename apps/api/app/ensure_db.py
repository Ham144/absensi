"""Create the named database on the existing cluster if it is missing.

Does not start a new Postgres instance. Uses DATABASE_URL from .env.
"""

from __future__ import annotations

from urllib.parse import urlparse, urlunparse

from psycopg import connect, sql

from app.config import settings


def database_name(url: str) -> str:
    path = urlparse(url).path.lstrip("/")
    if not path:
        raise ValueError("DATABASE_URL tidak berisi nama database")
    return path.split("/")[0]


def maintenance_url(url: str) -> str:
    parsed = urlparse(url)
    return urlunparse(parsed._replace(path="/postgres"))


def ensure_database(url: str | None = None) -> tuple[str, bool]:
    target = url or settings.database_url
    name = database_name(target)
    admin = maintenance_url(target)
    created = False
    with connect(admin, connect_timeout=8, autocommit=True) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (name,))
            if cur.fetchone() is None:
                cur.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(name)))
                created = True
    return name, created


if __name__ == "__main__":
    name, created = ensure_database()
    print(f"database={name} created={created}")
