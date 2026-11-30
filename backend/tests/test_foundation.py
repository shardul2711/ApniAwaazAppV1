import asyncio
import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.core.security import encrypt_token, decrypt_token, create_access_token, verify_access_token
from app.database.session import init_db, AsyncSessionLocal
from app.database.repositories import UserRepository


def test_security_encryption():
    sample_oauth_token = "swiggy_oauth_secret_token_xyz_987"
    encrypted = encrypt_token(sample_oauth_token)
    assert encrypted != sample_oauth_token
    decrypted = decrypt_token(encrypted)
    assert decrypted == sample_oauth_token


def test_jwt_generation_and_validation():
    user_id = "user_test_123"
    token = create_access_token(user_id)
    assert isinstance(token, str)
    verified = verify_access_token(token)
    assert verified == user_id


def test_database_and_user_creation():
    async def _run():
        await init_db()
        async with AsyncSessionLocal() as session:
            user = await UserRepository.get_or_create_default_user(session)
            assert user is not None
            assert user.elder_name == "Meera"
            assert user.phone_number == "+91 98712 34560"

    asyncio.run(_run())


def test_health_api():
    async def _run():
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/health")
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "success"
            assert data["data"]["status"] == "healthy"
            assert data["data"]["app"] == "Apni Awaaz Backend"

    asyncio.run(_run())


def test_integrations_api():
    async def _run():
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/api/v1/integrations")
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "success"
            providers = [item["provider"] for item in data["data"]]
            assert "instamart" in providers
            assert "uber" in providers
            assert "namma_yatri" in providers
            assert "android_device" in providers

    asyncio.run(_run())
