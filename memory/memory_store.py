import uuid
from datetime import datetime
from sqlalchemy import create_engine, Column, String, Text, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker
from config import MEMORY_DB_PATH

# ─────────────────────────────────────────
# 1. DATABASE SETUP
# ─────────────────────────────────────────
Base = declarative_base()
engine = create_engine(f"sqlite:///{MEMORY_DB_PATH}", echo=False)
SessionLocal = sessionmaker(bind=engine)


# ─────────────────────────────────────────
# 2. SESSION MODEL (database table)
# ─────────────────────────────────────────
class PipelineSession(Base):
    """Stores one complete pipeline run."""
    __tablename__ = "sessions"

    id           = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    task         = Column(String, nullable=False)
    pm_output    = Column(Text, default="")
    arch_output  = Column(Text, default="")
    dev_output   = Column(Text, default="")
    review_output= Column(Text, default="")
    test_output  = Column(Text, default="")
    status       = Column(String, default="pending")
    created_at   = Column(DateTime, default=datetime.utcnow)


# ─────────────────────────────────────────
# 3. INIT — creates the table if not exists
# ─────────────────────────────────────────
def init_db():
    """Creates all database tables."""
    Base.metadata.create_all(engine)
    print("✅ Memory DB initialized.")


# ─────────────────────────────────────────
# 4. SAVE a pipeline session
# ─────────────────────────────────────────
def save_session(session_id: str, data: dict) -> None:
    """
    Saves or updates a pipeline session in SQLite.
    data: dict with keys matching PipelineSession fields
    """
    db = SessionLocal()
    try:
        existing = db.query(PipelineSession).filter_by(id=session_id).first()
        if existing:
            # Update existing session
            for key, value in data.items():
                if hasattr(existing, key):
                    setattr(existing, key, value)
        else:
            # Create new session
            session = PipelineSession(id=session_id, **data)
            db.add(session)
        db.commit()
        print(f"✅ Session {session_id[:8]}... saved to memory.")
    except Exception as e:
        db.rollback()
        print(f"❌ Error saving session: {e}")
    finally:
        db.close()


# ─────────────────────────────────────────
# 5. LOAD a single session
# ─────────────────────────────────────────
def load_session(session_id: str) -> dict:
    """
    Loads a single session by ID.
    Returns dict or empty dict if not found.
    """
    db = SessionLocal()
    try:
        session = db.query(PipelineSession).filter_by(id=session_id).first()
        if not session:
            print(f"⚠️  Session {session_id} not found.")
            return {}
        return {
            "id": session.id,
            "task": session.task,
            "pm_output": session.pm_output,
            "arch_output": session.arch_output,
            "dev_output": session.dev_output,
            "review_output": session.review_output,
            "test_output": session.test_output,
            "status": session.status,
            "created_at": str(session.created_at)
        }
    except Exception as e:
        print(f"❌ Error loading session: {e}")
        return {}
    finally:
        db.close()


# ─────────────────────────────────────────
# 6. LIST all sessions (summary only)
# ─────────────────────────────────────────
def list_sessions() -> list:
    """
    Returns a list of all sessions with
    just id, task, status and created_at.
    """
    db = SessionLocal()
    try:
        sessions = db.query(PipelineSession).order_by(
            PipelineSession.created_at.desc()
        ).all()
        return [
            {
                "id": s.id,
                "task": s.task,
                "status": s.status,
                "created_at": str(s.created_at)
            }
            for s in sessions
        ]
    except Exception as e:
        print(f"❌ Error listing sessions: {e}")
        return []
    finally:
        db.close()


# ─────────────────────────────────────────
# 7. DELETE a session
# ─────────────────────────────────────────
def delete_session(session_id: str) -> None:
    """Deletes a session by ID."""
    db = SessionLocal()
    try:
        session = db.query(PipelineSession).filter_by(id=session_id).first()
        if session:
            db.delete(session)
            db.commit()
            print(f"✅ Session {session_id[:8]}... deleted.")
        else:
            print(f"⚠️  Session not found.")
    except Exception as e:
        db.rollback()
        print(f"❌ Error deleting session: {e}")
    finally:
        db.close()