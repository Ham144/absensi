"""Upsert kantor. Bisa satu baris atau CSV banyak kantor."""

from __future__ import annotations

import csv
from io import StringIO

from sqlalchemy.orm import Session

from app.db import SessionLocal
from app.models import Office


def upsert_office(
    db: Session,
    name: str,
    lat: float | None = None,
    lng: float | None = None,
    inner: float = 80,
    outer: float = 250,
    *,
    update_gps: bool = True,
) -> Office:
    name = name.strip()
    if not name:
        raise ValueError("nama kantor kosong")
    if inner >= outer:
        raise ValueError("inner harus lebih kecil dari outer")
    office = db.query(Office).filter(Office.name.ilike(name)).one_or_none()
    if office is None:
        office = Office(
            name=name,
            latitude=lat if update_gps else None,
            longitude=lng if update_gps else None,
            inner_radius_meters=inner,
            outer_radius_meters=outer,
        )
        db.add(office)
    else:
        if update_gps:
            if lat is not None:
                office.latitude = lat
            if lng is not None:
                office.longitude = lng
            office.inner_radius_meters = inner
            office.outer_radius_meters = outer
    db.flush()
    return office


def ensure_office_name(db: Session, name: str) -> Office:
    return upsert_office(db, name, update_gps=False)


def parse_office_csv(text: str) -> list[dict]:
    sample = text.lstrip("\ufeff")
    reader = csv.DictReader(StringIO(sample))
    if not reader.fieldnames:
        raise ValueError("CSV kosong")
    rows = []
    for i, raw in enumerate(reader, start=2):
        keys = {k.strip().lower(): (v or "").strip() for k, v in raw.items() if k}
        name = keys.get("name") or keys.get("kantor") or keys.get("office")
        lat = keys.get("lat") or keys.get("latitude")
        lng = keys.get("lng") or keys.get("longitude") or keys.get("lon")
        if not name or not lat or not lng:
            raise ValueError(f"baris {i}: wajib name,lat,lng")
        inner = keys.get("inner") or keys.get("inner_radius_meters") or "80"
        outer = keys.get("outer") or keys.get("outer_radius_meters") or "250"
        rows.append(
            {
                "name": name,
                "latitude": float(lat),
                "longitude": float(lng),
                "inner_radius_meters": float(inner),
                "outer_radius_meters": float(outer),
            }
        )
    if not rows:
        raise ValueError("CSV tidak berisi kantor")
    return rows


def seed_office(name: str, lat: float, lng: float, inner: float = 80, outer: float = 250) -> Office:
    db = SessionLocal()
    try:
        office = upsert_office(db, name, lat, lng, inner, outer)
        db.commit()
        db.refresh(office)
        return office
    finally:
        db.close()


def seed_csv(text: str) -> list[Office]:
    db = SessionLocal()
    try:
        out = []
        for row in parse_office_csv(text):
            out.append(
                upsert_office(
                    db,
                    row["name"],
                    row["latitude"],
                    row["longitude"],
                    row["inner_radius_meters"],
                    row["outer_radius_meters"],
                )
            )
        db.commit()
        for office in out:
            db.refresh(office)
        return out
    finally:
        db.close()


if __name__ == "__main__":
    import argparse
    from pathlib import Path

    p = argparse.ArgumentParser()
    p.add_argument("--csv", help="file CSV: name,lat,lng,inner,outer")
    p.add_argument("--name", help="satu kantor; nama sebaiknya sama dengan physicalDeliveryOfficeName AD")
    p.add_argument("--lat", type=float)
    p.add_argument("--lng", type=float)
    p.add_argument("--inner", type=float, default=80)
    p.add_argument("--outer", type=float, default=250)
    args = p.parse_args()
    if args.csv:
        rows = seed_csv(Path(args.csv).read_text(encoding="utf-8"))
        for row in rows:
            print(f"office id={row.id} name={row.name}")
        print(f"total={len(rows)}")
    elif args.name is not None and args.lat is not None and args.lng is not None:
        row = seed_office(args.name, args.lat, args.lng, args.inner, args.outer)
        print(f"office id={row.id} name={row.name} inner={row.inner_radius_meters} outer={row.outer_radius_meters}")
    else:
        p.error("isi --csv FILE atau --name --lat --lng")
