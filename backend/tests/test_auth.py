import pytest
from httpx import AsyncClient
from unittest.mock import AsyncMock, MagicMock, patch

from app.models.user import User, UserRole
from app.core.security import get_password_hash, verify_password
from app.core.auth import create_access_token, decode_access_token, require_roles
from app.config import settings


@pytest.fixture
def mock_db_session():
    session = AsyncMock()
    session.execute = AsyncMock()
    session.commit = AsyncMock()
    session.refresh = AsyncMock()
    session.add = MagicMock()
    return session


class TestPasswordSecurity:

    def test_hash_password_returns_string(self):
        password = "TestPass123"
        hashed = get_password_hash(password)
        assert isinstance(hashed, str)
        assert hashed != password

    def test_verify_password_correct(self):
        password = "TestPass123"
        hashed = get_password_hash(password)
        assert verify_password(password, hashed) is True

    def test_verify_password_incorrect(self):
        password = "TestPass123"
        wrong_password = "WrongPass456"
        hashed = get_password_hash(password)
        assert verify_password(wrong_password, hashed) is False

    def test_hash_is_deterministic_for_same_input(self):
        password = "SamePassword123"
        hash1 = get_password_hash(password)
        hash2 = get_password_hash(password)
        assert hash1 != hash2  # bcrypt salts are random

    def test_empty_string_password(self):
        hashed = get_password_hash("")
        assert isinstance(hashed, str)
        assert len(hashed) > 0


class TestJWTToken:

    def test_create_and_decode_token(self):
        data = {"sub": "1", "username": "testuser"}
        token = create_access_token(data)
        assert isinstance(token, str)
        payload = decode_access_token(token)
        assert payload is not None
        assert payload["sub"] == "1"
        assert payload["username"] == "testuser"

    def test_decode_invalid_token(self):
        payload = decode_access_token("invalid.token.here")
        assert payload is None

    def test_decode_empty_token(self):
        payload = decode_access_token("")
        assert payload is None

    def test_create_token_with_custom_expiry(self):
        from datetime import timedelta
        data = {"sub": "1", "username": "testuser"}
        token = create_access_token(data, expires_delta=timedelta(hours=2))
        payload = decode_access_token(token)
        assert payload is not None
        assert "exp" in payload

    def test_token_contains_expected_claims(self):
        data = {"sub": "42", "username": "admin_user", "role": "admin"}
        token = create_access_token(data)
        payload = decode_access_token(token)
        assert payload["sub"] == "42"
        assert payload["username"] == "admin_user"


class TestRegisterAPI:

    @pytest.mark.asyncio
    async def test_register_success(self, client: AsyncClient):
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "username": "newuser",
                "email": "newuser@test.com",
                "password": "Newpass123",
                "full_name": "New User",
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["username"] == "newuser"
        assert data["email"] == "newuser@test.com"
        assert data["role"] == "user"
        assert "hashed_password" not in data
        assert "id" in data

    @pytest.mark.asyncio
    async def test_register_duplicate_username(self, client: AsyncClient):
        await client.post(
            "/api/v1/auth/register",
            json={
                "username": "testuser",
                "email": "unique@test.com",
                "password": "Testpass123",
                "full_name": "Test User",
            },
        )
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "username": "testuser",
                "email": "another@test.com",
                "password": "Testpass123",
                "full_name": "Another User",
            },
        )
        assert response.status_code == 400
        assert "already registered" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_register_duplicate_email(self, client: AsyncClient):
        await client.post(
            "/api/v1/auth/register",
            json={
                "username": "user1",
                "email": "same@test.com",
                "password": "Testpass123",
                "full_name": "User One",
            },
        )
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "username": "user2",
                "email": "same@test.com",
                "password": "Testpass123",
                "full_name": "User Two",
            },
        )
        assert response.status_code == 400
        assert "already registered" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_register_weak_password_too_short(self, client: AsyncClient):
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "username": "weakuser",
                "email": "weak@test.com",
                "password": "weak",
                "full_name": "Weak User",
            },
        )
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_register_no_uppercase_password(self, client: AsyncClient):
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "username": "noupper",
                "email": "noupper@test.com",
                "password": "lowercase123",
                "full_name": "No Upper",
            },
        )
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_register_no_lowercase_password(self, client: AsyncClient):
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "username": "nolower",
                "email": "nolower@test.com",
                "password": "UPPERCASE123",
                "full_name": "No Lower",
            },
        )
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_register_no_digit_password(self, client: AsyncClient):
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "username": "nodigit",
                "email": "nodigit@test.com",
                "password": "NoDigitsHere",
                "full_name": "No Digit",
            },
        )
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_register_short_username(self, client: AsyncClient):
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "username": "ab",
                "email": "short@test.com",
                "password": "Testpass123",
                "full_name": "Short Name",
            },
        )
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_register_without_full_name(self, client: AsyncClient):
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "username": "noname",
                "email": "noname@test.com",
                "password": "Testpass123",
            },
        )
        assert response.status_code == 201
        assert response.json()["full_name"] is None


class TestLoginAPI:

    @pytest.mark.asyncio
    async def test_login_success(self, client: AsyncClient):
        await client.post(
            "/api/v1/auth/register",
            json={
                "username": "loginuser",
                "email": "login@test.com",
                "password": "Loginpass123",
                "full_name": "Login User",
            },
        )
        response = await client.post(
            "/api/v1/auth/login",
            json={"username": "loginuser", "password": "Loginpass123"},
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert "expires_in" in data

    @pytest.mark.asyncio
    async def test_login_wrong_password(self, client: AsyncClient):
        await client.post(
            "/api/v1/auth/register",
            json={
                "username": "wrongpwduser",
                "email": "wrongpwd@test.com",
                "password": "Correct123",
                "full_name": "Wrong Pwd",
            },
        )
        response = await client.post(
            "/api/v1/auth/login",
            json={"username": "wrongpwduser", "password": "WrongPassword"},
        )
        assert response.status_code == 401
        assert "Invalid" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_login_nonexistent_user(self, client: AsyncClient):
        response = await client.post(
            "/api/v1/auth/login",
            json={"username": "nonexistent", "password": "Somepass123"},
        )
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_login_returns_bearer_token_type(self, client: AsyncClient):
        await client.post(
            "/api/v1/auth/register",
            json={
                "username": "tokenuser",
                "email": "token@test.com",
                "password": "Tokenpass123",
                "full_name": "Token User",
            },
        )
        response = await client.post(
            "/api/v1/auth/login",
            json={"username": "tokenuser", "password": "Tokenpass123"},
        )
        assert response.json()["token_type"] == "bearer"


class TestGetCurrentUserAPI:

    @pytest.mark.asyncio
    async def test_get_me_with_token(self, client: AsyncClient, auth_headers: dict):
        response = await client.get("/api/v1/auth/me", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "testuser"
        assert "id" in data
        assert "role" in data

    @pytest.mark.asyncio
    async def test_get_me_without_token(self, client: AsyncClient):
        response = await client.get("/api/v1/auth/me")
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_get_me_with_invalid_token(self, client: AsyncClient):
        invalid_headers = {"Authorization": "Bearer invalid.token.here"}
        response = await client.get("/api/v1/auth/me", headers=invalid_headers)
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_get_me_with_malformed_header(self, client: AsyncClient):
        bad_headers = {"Authorization": "Basic sometoken"}
        response = await client.get("/api/v1/auth/me", headers=bad_headers)
        assert response.status_code == 401


class TestUpdateUserAPI:

    @pytest.mark.asyncio
    async def test_update_me_success(self, client: AsyncClient, auth_headers: dict):
        response = await client.put(
            "/api/v1/auth/me",
            headers=auth_headers,
            json={"full_name": "Updated Name", "email": "updated@test.com"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["full_name"] == "Updated Name"
        assert data["email"] == "updated@test.com"

    @pytest.mark.asyncio
    async def test_update_me_partial(self, client: AsyncClient, auth_headers: dict):
        response = await client.put(
            "/api/v1/auth/me",
            headers=auth_headers,
            json={"full_name": "Only Name Update"},
        )
        assert response.status_code == 200
        assert response.json()["full_name"] == "Only Name Update"

    @pytest.mark.asyncio
    async def test_update_me_without_token(self, client: AsyncClient):
        response = await client.put(
            "/api/v1/auth/me",
            json={"full_name": "Hacker"},
        )
        assert response.status_code == 401


class TestLogoutAPI:

    @pytest.mark.asyncio
    async def test_logout_with_token(self, client: AsyncClient, auth_headers: dict):
        response = await client.post("/api/v1/auth/logout", headers=auth_headers)
        assert response.status_code == 200
        assert response.json()["message"] == "Successfully logged out"

    @pytest.mark.asyncio
    async def test_logout_without_token(self, client: AsyncClient):
        response = await client.post("/api/v1/auth/logout")
        assert response.status_code == 401


class TestRoleBasedAccess:

    @pytest.mark.asyncio
    async def test_default_role_is_user(self, client: AsyncClient):
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "username": "rolecheck",
                "email": "role@test.com",
                "password": "Rolepass123",
                "full_name": "Role Check",
            },
        )
        assert response.status_code == 201
        assert response.json()["role"] == "user"

    @pytest.mark.asyncio
    async def test_require_roles_decorator_exists(self):
        checker = require_roles([UserRole.ADMIN])
        assert callable(checker)


class TestHealthEndpoint:

    @pytest.mark.asyncio
    async def test_health_check(self, client: AsyncClient):
        response = await client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
