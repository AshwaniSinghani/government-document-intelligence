from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from config.settings import DATABASE_URL

engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(bind=engine)


def test_connection():
    with engine.begin() as conn:
        # 1. Insert a sample source record
        conn.execute(
            text("""government-document-intelligence root folde
                INSERT INTO sources (source_name, source_type, base_url, license_info)
                VALUES (:name, :type, :url, :license)
                ON CONFLICT DO NOTHING;
            """),
            {
                "name": "data.gov.in Mandi Commodity Prices",
                "type": "API",
                "url": "https://data.gov.in",
                "license": "Government Open Data License - India (GODL)",
            },
        )

        # 2. Fetch and print all sources
        rows = conn.execute(text("SELECT source_id, source_name, source_type FROM sources;")).fetchall()
        print("Connected to PostgreSQL! Current rows in 'sources':")
        for row in rows:
            print(row)


if __name__ == "__main__":
    test_connection()
