from sqlalchemy import Column, Integer, String, Text, DateTime, JSON
from sqlalchemy.sql import func
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class Candidate(Base):
    __tablename__ = 'candidates'
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=True)
    email = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    resume_text = Column(Text)
    parsed = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Job(Base):
    __tablename__ = 'jobs'
    id = Column(Integer, primary_key=True)
    title = Column(String)
    description = Column(Text)
    jd_parsed = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class CandidateMatch(Base):
    __tablename__ = 'candidate_matches'
    id = Column(Integer, primary_key=True)
    candidate_id = Column(Integer)
    job_id = Column(Integer)
    score = Column(Integer)
    details = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class VerificationJob(Base):
    __tablename__ = 'verification_jobs'
    id = Column(Integer, primary_key=True)
    candidate_id = Column(Integer)
    status = Column(String, default='pending')
    provider = Column(String)
    result = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
