"""
Shared database utilities and configurations for MandiAI services.
"""

import os
from typing import AsyncGenerator

from sqlalchemy import create_engine, MetaData
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import redis.asyncio as redis
from influxdb_client.client.influxdb_client_async import InfluxDBClientAsync


# Database URLs from environment variables
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://mandi_user:mandi_password@localhost:5432/mandi_ai")
ASYNC_DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://")
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
INFLUXDB_URL = os.getenv("INFLUXDB_URL", "http://localhost:8086")
INFLUXDB_TOKEN = os.getenv("INFLUXDB_TOKEN", "mandi-admin-token")
INFLUXDB_ORG = os.getenv("INFLUXDB_ORG", "mandi-ai")
INFLUXDB_BUCKET = os.getenv("INFLUXDB_BUCKET", "price-data")

# SQLAlchemy setup
engine = create_engine(DATABASE_URL, echo=False)
async_engine = create_async_engine(ASYNC_DATABASE_URL, echo=False)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
AsyncSessionLocal = async_sessionmaker(
    async_engine, class_=AsyncSession, expire_on_commit=False
)

Base = declarative_base()
metadata = MetaData()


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


class RedisClient:
    """Redis client wrapper"""
    
    def __init__(self):
        self.redis = None
    
    async def connect(self):
        """Connect to Redis"""
        self.redis = redis.from_url(REDIS_URL, decode_responses=True)
        return self.redis
    
    async def disconnect(self):
        """Disconnect from Redis"""
        if self.redis:
            await self.redis.close()
    
    async def get(self, key: str):
        """Get value from Redis"""
        if not self.redis:
            await self.connect()
        return await self.redis.get(key)
    
    async def set(self, key: str, value: str, expire: int = None):
        """Set value in Redis"""
        if not self.redis:
            await self.connect()
        return await self.redis.set(key, value, ex=expire)
    
    async def delete(self, key: str):
        """Delete key from Redis"""
        if not self.redis:
            await self.connect()
        return await self.redis.delete(key)
    
    async def exists(self, key: str):
        """Check if key exists in Redis"""
        if not self.redis:
            await self.connect()
        return await self.redis.exists(key)


class InfluxDBClient:
    """InfluxDB client wrapper for time series data"""
    
    def __init__(self):
        self.client = None
        self.write_api = None
        self.query_api = None
    
    async def connect(self):
        """Connect to InfluxDB"""
        self.client = InfluxDBClientAsync(
            url=INFLUXDB_URL,
            token=INFLUXDB_TOKEN,
            org=INFLUXDB_ORG
        )
        self.write_api = self.client.write_api()
        self.query_api = self.client.query_api()
        return self.client
    
    async def disconnect(self):
        """Disconnect from InfluxDB"""
        if self.client:
            await self.client.close()
    
    async def write_point(self, point):
        """Write a point to InfluxDB"""
        if not self.write_api:
            await self.connect()
        return await self.write_api.write(bucket=INFLUXDB_BUCKET, record=point)
    
    async def query(self, query: str):
        """Execute a query on InfluxDB"""
        if not self.query_api:
            await self.connect()
        return await self.query_api.query(query, org=INFLUXDB_ORG)


# Global instances
redis_client = RedisClient()
influxdb_client = InfluxDBClient()


async def init_databases():
    """Initialize all database connections"""
    await redis_client.connect()
    await influxdb_client.connect()


async def close_databases():
    """Close all database connections"""
    await redis_client.disconnect()
    await influxdb_client.disconnect()
    await async_engine.dispose()