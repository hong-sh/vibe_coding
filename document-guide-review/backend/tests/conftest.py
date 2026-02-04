import pytest
import asyncio
from typing import AsyncGenerator, Generator
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import NullPool

from app.main import app
from app.core.database import Base, get_db
from app.core.config import get_settings
from app.models.models import User, Guide

# Use an in-memory SQLite database for testing or a separate test DB
# For async, we use aiosqlite
TEST_DATABASE_URL = "sqlite+aiosqlite:///./test.db"

@pytest.fixture(autouse=True)
def mock_rabbitmq(monkeypatch):
    """Mock RabbitMQ methods to prevent actual connection attempts."""
    from app.core.queue import RabbitMQClient
    
    async def mock_connect(*args, **kwargs):
        pass
        
    async def mock_close(*args, **kwargs):
        pass
        
    async def mock_publish(*args, **kwargs):
        pass
        
    async def mock_consume(*args, **kwargs):
        pass
        
    monkeypatch.setattr(RabbitMQClient, "connect", mock_connect)
    monkeypatch.setattr(RabbitMQClient, "close", mock_close)
    monkeypatch.setattr(RabbitMQClient, "publish", mock_publish)
    monkeypatch.setattr(RabbitMQClient, "consume", mock_consume)

@pytest.fixture(scope="session")
def event_loop() -> Generator:
    """Create an instance of the default event loop for each test case."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture(scope="session")
async def db_engine():
    engine = create_async_engine(TEST_DATABASE_URL, poolclass=NullPool)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()

@pytest.fixture(scope="function")
async def db_session(db_engine) -> AsyncGenerator[AsyncSession, None]:
    async_session = async_sessionmaker(db_engine, expire_on_commit=False)
    async with async_session() as session:
        yield session
        await session.rollback()

@pytest.fixture(scope="function")
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    # Override get_db dependency
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    
    # Mock RabbitMQ client in app state if necessary, or let it fail gently (we should mock it)
    # Here we assume RabbitMQ is not critical for basic API tests unless we trigger it
    
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac
    
    app.dependency_overrides.clear()

@pytest.fixture
def mock_user_token():
    # Return a mock JWT token if authentication is needed, 
    # OR we can override get_current_user dependency.
    # Overriding dependency is easier.
    return "mock_token"

@pytest.fixture
async def authenticated_client(client, db_session):
    # Create a test user
    user = User(
        username="testuser",
        email="test@example.com",
        password_hash="hashed_secret", # In real test use hashing
        is_active=True,
        roles={"roles": ["USER"]}
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    
    # Override get_current_user
    from app.api.deps import get_current_user
    app.dependency_overrides[get_current_user] = lambda: user
    
    return client

@pytest.fixture
async def admin_client(client, db_session):
    # Create a admin user
    user = User(
        username="admin",
        email="admin@example.com",
        password_hash="hashed_secret", 
        is_active=True,
        roles={"roles": ["ADMIN"]}
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    
    from app.api.deps import get_current_user
    app.dependency_overrides[get_current_user] = lambda: user
    
    return client
