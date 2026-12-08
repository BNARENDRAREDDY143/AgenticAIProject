"""Database models for papers and persisted research outputs."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from database.db_manager import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class AuthSession(Base):
    __tablename__ = "auth_sessions"
    token_hash = Column(String(64), primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    expires_at = Column(DateTime, nullable=False, index=True)

class Paper(Base):
    __tablename__ = "papers"
    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    title = Column(String(500), nullable=False)
    filename = Column(String(500), nullable=False)
    stored_path = Column(String(1000), nullable=False)
    authors = Column(Text, default="Not found")
    publication_year = Column(String(20), default="Not found")
    abstract = Column(Text, default="Not found")
    doi = Column(String(200), default="Not found")
    topic = Column(String(200), default="Uncategorized")
    processing_status = Column(String(40), default="indexed")
    created_at = Column(DateTime, default=datetime.utcnow)
    chunks = relationship("PaperChunk", back_populates="paper", cascade="all, delete-orphan")
    analyses = relationship("PaperAnalysis", back_populates="paper", cascade="all, delete-orphan")

class PaperChunk(Base):
    __tablename__ = "paper_chunks"
    id = Column(Integer, primary_key=True, index=True)
    paper_id = Column(Integer, ForeignKey("papers.id"), nullable=False, index=True)
    page_number = Column(Integer)
    content = Column(Text, nullable=False)
    paper = relationship("Paper", back_populates="chunks")

class PaperAnalysis(Base):
    __tablename__ = "paper_analyses"
    id = Column(Integer, primary_key=True, index=True)
    paper_id = Column(Integer, ForeignKey("papers.id"), nullable=False, index=True)
    kind = Column(String(80), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    paper = relationship("Paper", back_populates="analyses")

class ChatMessage(Base):
    __tablename__ = "chat_messages"
    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    selected_model = Column(String(80), nullable=False)
    paper_ids = Column(Text, default="[]")
    created_at = Column(DateTime, default=datetime.utcnow)

class ResearchGap(Base):
    __tablename__ = "research_gaps"
    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=False)
    evidence = Column(Text, nullable=False)
    paper_ids = Column(Text, default="[]")
    created_at = Column(DateTime, default=datetime.utcnow)

class Reference(Base):
    __tablename__ = "references"
    id = Column(Integer, primary_key=True, index=True)
    paper_id = Column(Integer, ForeignKey("papers.id"), nullable=True)
    title = Column(Text, nullable=False)
    authors = Column(Text, default="Not found")
    publication_year = Column(String(20), default="Not found")
    doi = Column(String(200), default="Not found")
    source = Column(String(100), default="Extracted from uploaded paper")
