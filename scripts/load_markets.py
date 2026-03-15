"""Script for importing markets from the source CSV into SQLite."""

import csv
from pathlib import Path

from sqlalchemy import select

from database import SessionLocal, init_db
from models.market import Market

from core.config import CSV_PATH

# python3 -m scripts.load_markets


def to_float(value: str) -> float | None:
    """Convert a non-empty numeric string to ``float``."""
    value = value.strip()
    if not value:
        return None
    return float(value)


def clean(value: str) -> str | None:
    """Trim text values and convert empty strings to ``None``."""
    value = value.strip()
    return value or None


def load_markets_from_csv(csv_path: Path) -> None:
    """Import missing markets from the CSV file into the database."""
    with SessionLocal() as session:
        existing_ids = set(session.scalars(select(Market.id)))
        markets_to_create: list[Market] = []

        with csv_path.open("r", encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)

            for row in reader:
                market_id = int(row["FMID"])

                if market_id in existing_ids:
                    continue

                markets_to_create.append(
                    Market(
                        id=market_id,
                        market_name=row["MarketName"].strip(),
                        street=clean(row["street"]),
                        city=row["city"].strip(),
                        county=clean(row["County"]),
                        state=row["State"].strip(),
                        zip_code=row["zip"].strip(),
                        latitude=to_float(row["y"]),
                        longitude=to_float(row["x"]),
                        website=clean(row["Website"]),
                        location=clean(row["Location"]),
                        update_time=clean(row["updateTime"]),
                    )
                )
                existing_ids.add(market_id)

        session.add_all(markets_to_create)
        session.commit()


if __name__ == "__main__":
    init_db()
    load_markets_from_csv(CSV_PATH)
    print("Markets imported successfully.")
