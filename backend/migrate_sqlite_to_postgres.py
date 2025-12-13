from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Import models DIRECTLY (no circular imports)
from app.models import Submission, ReviewResult
from app.database import Base

# ---------- DATABASE URLS ----------
SQLITE_DB_URL = "sqlite:///./codeaudit.db"
POSTGRES_DB_URL = "postgresql://postgres:Q2%40impact@localhost:5432/codeaudit"

# ---------- ENGINES ----------
sqlite_engine = create_engine(SQLITE_DB_URL)
postgres_engine = create_engine(POSTGRES_DB_URL)

# ---------- SESSIONS ----------
SQLiteSession = sessionmaker(bind=sqlite_engine)
PostgresSession = sessionmaker(bind=postgres_engine)

sqlite_db = SQLiteSession()
postgres_db = PostgresSession()

# ---------- CREATE TABLES IN POSTGRES ----------
Base.metadata.create_all(bind=postgres_engine)


def migrate_submissions():
    submissions = sqlite_db.query(Submission).all()

    for sub in submissions:
        postgres_db.merge(
            Submission(
                id=sub.id,
                filename=sub.filename,
                storage_path=sub.storage_path,
                language=sub.language,
                status=sub.status,
                created_at=sub.created_at
            )
        )

    postgres_db.commit()
    print(f"✅ Migrated {len(submissions)} submissions")


def migrate_review_results():
    results = sqlite_db.query(ReviewResult).all()

    for res in results:
        postgres_db.merge(
            ReviewResult(
                id=res.id,
                submission_id=res.submission_id,
                score=res.score,
                summary=res.summary,
                issues=res.issues,
                created_at=res.created_at
            )
        )

    postgres_db.commit()
    print(f"✅ Migrated {len(results)} review results")


if __name__ == "__main__":
    migrate_submissions()
    migrate_review_results()

    sqlite_db.close()
    postgres_db.close()
    print("🎉 SQLite → PostgreSQL migration complete")
