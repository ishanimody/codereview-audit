import os

POSTGRES_DB_URL = os.getenv("DATABASE_URL")
if not POSTGRES_DB_URL:
    raise RuntimeError("DATABASE_URL is not set")

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models import Submission, ReviewResult

SQLITE_DB_URL = "sqlite:///./codeaudit.db"

sqlite_engine = create_engine(SQLITE_DB_URL)
postgres_engine = create_engine(POSTGRES_DB_URL)

SQLiteSession = sessionmaker(bind=sqlite_engine)
PostgresSession = sessionmaker(bind=postgres_engine)

sqlite_db = SQLiteSession()
postgres_db = PostgresSession()


def migrate_submissions():
    rows = sqlite_db.query(Submission).all()
    for r in rows:
        postgres_db.merge(
            Submission(
                id=r.id,
                filename=r.filename,
                storage_path=r.storage_path,
                language=r.language,
                status=r.status,
                created_at=r.created_at,
            )
        )
    postgres_db.commit()
    print(f"✅ Migrated {len(rows)} submissions")


def migrate_review_results():
    rows = sqlite_db.query(ReviewResult).all()
    for r in rows:
        postgres_db.merge(
            ReviewResult(
                id=r.id,
                submission_id=r.submission_id,
                score=r.score,
                summary=r.summary,
                issues=r.issues,
                created_at=r.created_at,
            )
        )
    postgres_db.commit()
    print(f"✅ Migrated {len(rows)} review results")


if __name__ == "__main__":
    migrate_submissions()
    migrate_review_results()
    sqlite_db.close()
    postgres_db.close()
    print("🎉 SQLite → Supabase migration complete")
