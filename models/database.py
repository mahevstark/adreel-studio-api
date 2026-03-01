import os
import uuid
from datetime import datetime
from sqlalchemy import create_engine, Column, String, Boolean, DateTime, Text, ForeignKey, Enum as SAEnum
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
import enum

# Use SQLite as default (works on Render free tier, no external DB needed)
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:////tmp/adreel.db")

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class GenerationType(str, enum.Enum):
    DEAL_TICKET = "DEAL_TICKET"
    REEL_VIDEO = "REEL_VIDEO"


class GenerationStatus(str, enum.Enum):
    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    DONE = "DONE"
    FAILED = "FAILED"


class Project(Base):
    __tablename__ = "projects"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, nullable=True)           # Supabase auth user id
    session_id = Column(String, nullable=True)        # Guest session id
    title = Column(String, nullable=False)
    prompt = Column(Text, nullable=False)
    language = Column(String, default="english")
    voice_id = Column(String, default="professional_male")
    avatar_id = Column(String, default="avatar_1_business")
    captions_enabled = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    generations = relationship("Generation", back_populates="project", cascade="all, delete-orphan")


class Generation(Base):
    __tablename__ = "generations"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)
    type = Column(SAEnum(GenerationType), nullable=False)
    status = Column(SAEnum(GenerationStatus), default=GenerationStatus.QUEUED)
    output_json = Column(Text, nullable=True)         # JSON string
    output_video_url = Column(String, nullable=True)
    output_srt_url = Column(String, nullable=True)
    error_message = Column(Text, nullable=True)
    started_at = Column(DateTime, nullable=True)
    finished_at = Column(DateTime, nullable=True)

    project = relationship("Project", back_populates="generations")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
