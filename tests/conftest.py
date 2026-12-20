import uuid
from collections.abc import AsyncGenerator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.config import get_settings
from app.db.session import get_db
from app.main import app

settings = get_settings()

# Test the schema installed by Alembic, including native PostgreSQL enums.
test_url = make_url(str(settings.database_url))
if not test_url.database or not test_url.database.endswith("_test"):
    raise pytest.UsageError("Use a dedicated database ending in _test. Run make test.")

test_engine = create_async_engine(test_url, poolclass=NullPool)


@pytest.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    # Service methods commit. Keep their changes inside a per-test savepoint.
    async with test_engine.connect() as connection:
        transaction = await connection.begin()
        try:
            async with AsyncSession(
                bind=connection,
                expire_on_commit=False,
                autoflush=False,
                join_transaction_mode="create_savepoint",
            ) as session:
                yield session
        finally:
            await transaction.rollback()


@pytest.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    try:
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
        ) as ac:
            yield ac
    finally:
        app.dependency_overrides.pop(get_db, None)


@pytest.fixture
def unique_email() -> str:
    return f"test-{uuid.uuid4().hex[:8]}@example.com"


@pytest.fixture
def test_user_data(unique_email: str) -> dict[str, str]:
    return {
        "email": unique_email,
        "password": "testpassword123",
        "full_name": "Test User",
    }


@pytest.fixture
def test_user_data_2() -> dict[str, str]:
    return {
        "email": f"test2-{uuid.uuid4().hex[:8]}@example.com",
        "password": "testpassword456",
        "full_name": "Test User 2",
    }


@pytest.fixture
async def registered_user(client: AsyncClient, test_user_data: dict[str, str]) -> dict[str, str]:
    response = await client.post("/api/v1/auth/register", json=test_user_data)
    assert response.status_code == 201
    return test_user_data


@pytest.fixture
async def auth_headers(client: AsyncClient, registered_user: dict[str, str]) -> dict[str, str]:
    response = await client.post(
        "/api/v1/auth/login",
        data={
            "username": registered_user["email"],
            "password": registered_user["password"],
        },
    )
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
async def registered_user_2(
    client: AsyncClient, test_user_data_2: dict[str, str]
) -> dict[str, str]:
    response = await client.post("/api/v1/auth/register", json=test_user_data_2)
    assert response.status_code == 201
    return test_user_data_2


@pytest.fixture
async def auth_headers_user2(
    client: AsyncClient, registered_user_2: dict[str, str]
) -> dict[str, str]:
    response = await client.post(
        "/api/v1/auth/login",
        data={
            "username": registered_user_2["email"],
            "password": registered_user_2["password"],
        },
    )
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
