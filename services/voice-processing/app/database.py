"""
Database configuration for Voice Processing Service
"""

import os
from typing import AsyncGenerator

from sqlalchemy import create_engine, MetaData, Table, Column, String, DateTime, Boolean, Float, Text, Integer
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.dialects.postgresql import UUID
import uuid
from datetime import datetime

from .config import settings

# Database URLs
DATABASE_URL = settings.database_url
ASYNC_DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://")

# SQLAlchemy setup
engine = create_engine(DATABASE_URL, echo=False)
async_engine = create_async_engine(ASYNC_DATABASE_URL, echo=False)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
AsyncSessionLocal = async_sessionmaker(
    async_engine, class_=AsyncSession, expire_on_commit=False
)

Base = declarative_base()
metadata = MetaData()

# Voice processing logs table
voice_processing_logs = Table(
    'voice_processing_logs',
    metadata,
    Column('id', UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
    Column('user_id', String(255), nullable=True),
    Column('operation_type', String(50), nullable=False),
    Column('language', String(10), nullable=False),
    Column('success', Boolean, nullable=False),
    Column('processing_time', Float, nullable=False),
    Column('confidence', Float, nullable=True),
    Column('error_message', Text, nullable=True),
    Column('audio_duration', Float, nullable=True),
    Column('text_length', Integer, nullable=True),
    Column('created_at', DateTime, nullable=False, default=datetime.utcnow),
    schema='voice_processing'
)

# Voice profiles table
voice_profiles = Table(
    'voice_profiles',
    metadata,
    Column('id', UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
    Column('profile_id', String(50), unique=True, nullable=False),
    Column('name', String(100), nullable=False),
    Column('language', String(10), nullable=False),
    Column('gender', String(20), nullable=False),
    Column('age_group', String(20), nullable=False),
    Column('description', Text, nullable=True),
    Column('is_active', Boolean, default=True),
    Column('created_at', DateTime, nullable=False, default=datetime.utcnow),
    schema='voice_processing'
)

# Language support table
language_support = Table(
    'language_support',
    metadata,
    Column('id', UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
    Column('language_code', String(10), unique=True, nullable=False),
    Column('language_name', String(100), nullable=False),
    Column('native_name', String(100), nullable=False),
    Column('speech_recognition_supported', Boolean, default=False),
    Column('text_to_speech_supported', Boolean, default=False),
    Column('quality_score', Float, default=0.0),
    Column('regional_dialects', Text, nullable=True),  # JSON array
    Column('is_active', Boolean, default=True),
    Column('created_at', DateTime, nullable=False, default=datetime.utcnow),
    schema='voice_processing'
)


async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    """Get async database session"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


def get_session():
    """Get synchronous database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


async def init_database():
    """Initialize database tables"""
    async with async_engine.begin() as conn:
        await conn.run_sync(metadata.create_all)


async def close_database():
    """Close database connections"""
    await async_engine.dispose()