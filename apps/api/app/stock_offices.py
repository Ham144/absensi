"""Read warehouse names from the existing stock_opname database on the same cluster."""

from urllib.parse import urlparse, urlunparse

from psycopg import connect

from app.config import settings


def sibling_url(database: str) -> str:
    parsed = urlparse(settings.database_url)
    return urlunparse(parsed._replace(path=f"/{database}"))


def list_stock_office_names() -> list[str]:
    url = sibling_url("stock_opname")
    with connect(url, connect_timeout=8) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT DISTINCT "officeName"
                FROM "OfficeMapping"
                WHERE "officeName" IS NOT NULL AND btrim("officeName") <> ''
                ORDER BY 1
                """
            )
            return [row[0].strip() for row in cur.fetchall()]


if __name__ == "__main__":
    from app.db import SessionLocal
    from app.seed import ensure_office_name

    names = list_stock_office_names()
    db = SessionLocal()
    try:
        for name in names:
            ensure_office_name(db, name)
        db.commit()
        print(f"imported {len(names)} offices: {', '.join(names)}")
    finally:
        db.close()
