from sqlalchemy import Column, String, Text, DateTime, Integer
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid
from app.db.database import Base

class ChatHistory(Base):
    __tablename__ = "chat_history"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    model = Column(String(50), default="mistral")
    prompt_type = Column(String(50), default="general")
    timestamp = Column(DateTime, default=datetime.utcnow)

class IncidentReport(Base):
    __tablename__ = "incident_reports"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(255), nullable=False)
    severity = Column(String(50), nullable=False)
    affected_systems = Column(Text)
    description = Column(Text)
    raw_logs = Column(Text)
    report = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)

class DocumentRecord(Base):
    __tablename__ = "documents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    filename = Column(String(255), nullable=False)
    doc_type = Column(String(100))
    chunks_added = Column(Integer, default=0)
    file_size = Column(Integer, default=0)
    timestamp = Column(DateTime, default=datetime.utcnow)