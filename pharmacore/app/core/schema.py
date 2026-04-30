"""SQLite compatibility helpers for evolving the prototype schema."""

from sqlalchemy import text
from .extensions import db


METADATA_COLUMNS = {
    "source": "VARCHAR(50) DEFAULT 'curated'",
    "data_version": "VARCHAR(50) DEFAULT 'v1_seed'",
    "source_url": "TEXT",
}

PRODUCT_COLUMNS = {
    "description": "TEXT",
    "category": "VARCHAR(50) DEFAULT 'General'",
    "sub_category": "VARCHAR(50)",
    "status": "VARCHAR(20) DEFAULT 'in_stock'",
    "image_url": "VARCHAR(255)",
}


def evolve_schema() -> None:
    """Safely evolve SQLite schema by adding missing columns to existing tables."""
    engine = db.engine
    if not engine.url.drivername.startswith("sqlite"):
        return

    with engine.begin() as connection:
        # Update drugs and interactions
        for table in ("drugs", "interactions"):
            existing = {
                row[1]
                for row in connection.execute(text(f"PRAGMA table_info({table})")).fetchall()
            }
            for column, column_type in METADATA_COLUMNS.items():
                if column not in existing:
                    connection.execute(
                        text(f"ALTER TABLE {table} ADD COLUMN {column} {column_type}")
                    )
        
        # Update products
        existing_products = {
            row[1]
            for row in connection.execute(text("PRAGMA table_info(products)")).fetchall()
        }
        for column, column_type in PRODUCT_COLUMNS.items():
            if column not in existing_products:
                connection.execute(
                    text(f"ALTER TABLE products ADD COLUMN {column} {column_type}")
                )
