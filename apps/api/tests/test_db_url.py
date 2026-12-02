from app.db import sqlalchemy_url
from app.ensure_db import database_name, maintenance_url


def test_prisma_style_url_uses_psycopg3():
    assert sqlalchemy_url("postgresql://u:p@192.168.169.12:5432/absensi").startswith(
        "postgresql+psycopg://"
    )


def test_already_psycopg_unchanged():
    url = "postgresql+psycopg://u:p@h/db"
    assert sqlalchemy_url(url) == url


def test_maintenance_url_uses_postgres_db():
    url = "postgresql://hamb:x@192.168.169.12:5432/absensi"
    assert database_name(url) == "absensi"
    assert maintenance_url(url).endswith("/postgres")
