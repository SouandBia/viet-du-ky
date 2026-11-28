"""Opt-in, append-only import of reviewed local WGS84 GeoJSON game polygons."""

import argparse
import asyncio
import hashlib
import json
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

from app.core.config import settings
from app.database.session import one, query, sessions

Position = tuple[
    Annotated[float, Field(ge=102, le=118)], Annotated[float, Field(ge=8, le=24)]
]


class Polygon(BaseModel):
    model_config = ConfigDict(extra="forbid")
    type: Literal["Polygon"]
    coordinates: list[
        Annotated[list[Position], Field(min_length=4, max_length=1000)]
    ] = Field(min_length=1, max_length=20)


class Properties(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    id: str = Field(pattern=r"^reviewed-[a-z0-9-]{1,50}$")
    location_id: str = Field(pattern=r"^[a-z0-9-]{1,64}$")
    label: str = Field(min_length=2, max_length=80)
    layer: Literal["protected", "property"]
    classification: Literal[
        "protected", "commercial", "production", "agriculture", "residential", "pending"
    ]
    rent: int = Field(0, ge=0, le=1000)


class Feature(BaseModel):
    model_config = ConfigDict(extra="forbid")
    type: Literal["Feature"]
    properties: Properties
    geometry: Polygon


class Dataset(BaseModel):
    model_config = ConfigDict(extra="forbid")
    type: Literal["FeatureCollection"]
    features: list[Feature] = Field(min_length=1, max_length=500)


async def import_dataset(db, dataset: Dataset, provenance: str):
    await query(db, "SELECT pg_advisory_xact_lock(47011)")
    for feature in sorted(
        dataset.features, key=lambda item: item.properties.layer != "protected"
    ):
        item = feature.properties
        geometry = feature.geometry.model_dump_json()
        checks = await one(
            db,
            """
            WITH incoming AS (SELECT ST_SetSRID(ST_GeomFromGeoJSON(CAST(:geo AS text)),4326) AS geom)
            SELECT ST_IsValid(geom) AND NOT ST_IsEmpty(geom) AS valid,
              ST_Intersects(geom,ST_MakeEnvelope(106.66,17.265,106.69,17.295,4326)) AS in_starter_zone
            FROM incoming
        """,
            geo=geometry,
        )
        if not checks.valid or checks.in_starter_zone:
            raise ValueError(f"Invalid polygon or reserved area: {item.id}")
        if (item.layer == "protected") != (item.classification == "protected"):
            raise ValueError(f"Inconsistent layer and classification: {item.id}")
        table = "protected_areas" if item.layer == "protected" else "properties"
        old = await one(db, f"SELECT source FROM {table} WHERE id=:id", id=item.id)
        if old:
            if old.source != provenance:
                raise ValueError(
                    f"Identifier already exists in another reviewed dataset: {item.id}"
                )
            continue
        if not await one(
            db, "SELECT id FROM locations WHERE id=:id", id=item.location_id
        ):
            raise ValueError(f"Unknown location: {item.location_id}")
        if item.layer == "protected":
            lease = await one(
                db,
                """
                SELECT l.id FROM leases l JOIN properties p ON p.id=l.property_id
                WHERE l.ended_at IS NULL AND (l.is_starter OR l.expires_at>now())
                  AND ST_Intersects(p.shape,ST_SetSRID(ST_GeomFromGeoJSON(CAST(:geo AS text)),4326)) LIMIT 1
            """,
                geo=geometry,
            )
            if lease:
                raise ValueError(f"Protected area overlaps an active lease: {item.id}")
            await query(
                db,
                """
                INSERT INTO protected_areas VALUES (:id,:region,:label,:source,ST_SetSRID(ST_GeomFromGeoJSON(CAST(:geo AS text)),4326))
            """,
                id=item.id,
                region=item.location_id,
                label=item.label,
                source=provenance,
                geo=geometry,
            )
        else:
            approved = item.classification != "pending"
            if approved and item.rent < 1:
                raise ValueError(f"Rent must be positive: {item.id}")
            overlap = await one(
                db,
                """
                SELECT id FROM properties WHERE ST_Intersects(shape,ST_SetSRID(ST_GeomFromGeoJSON(CAST(:geo AS text)),4326))
                UNION ALL SELECT id FROM protected_areas
                WHERE ST_Intersects(shape,ST_SetSRID(ST_GeomFromGeoJSON(CAST(:geo AS text)),4326)) LIMIT 1
            """,
                geo=geometry,
            )
            if approved and overlap:
                raise ValueError(
                    f"Property overlaps a plot or protected area: {item.id}"
                )
            await query(
                db,
                """
                INSERT INTO properties VALUES (:id,:region,:kind,:label,:rent,:approved,:source,
                    ST_SetSRID(ST_GeomFromGeoJSON(CAST(:geo AS text)),4326))
            """,
                id=item.id,
                region=item.location_id,
                kind=item.classification,
                label=item.label,
                rent=item.rent,
                approved=approved,
                source=provenance,
                geo=geometry,
            )


async def main(args):
    if settings().osm_data_mode != "reviewed":
        raise SystemExit("Set OSM_DATA_MODE=reviewed after approval.")
    with args.path.open("rb") as source:
        raw = source.read(4 * 1024 * 1024 + 1)
    if len(raw) > 4 * 1024 * 1024:
        raise SystemExit("GeoJSON exceeds 4 MiB.")
    dataset = Dataset.model_validate_json(raw)
    if len({item.properties.id for item in dataset.features}) != len(dataset.features):
        raise SystemExit("Duplicate feature IDs.")
    provenance = json.dumps(
        {
            "source": args.source,
            "license": args.license,
            "review": args.review,
            "sha256": hashlib.sha256(raw).hexdigest(),
        },
        sort_keys=True,
    )
    try:
        async with sessions()() as session, session.begin():
            await import_dataset(session, dataset, provenance)
    finally:
        await sessions().kw["bind"].dispose()
    print(f"Processed {len(dataset.features)} reviewed features.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--source", required=True)
    parser.add_argument("--license", required=True)
    parser.add_argument(
        "--review",
        required=True,
        help="Approved provenance, release, and boundary review ID.",
    )
    asyncio.run(main(parser.parse_args()))
