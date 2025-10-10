"""
Tests for authentication module
"""
import pytest
from backend.auth import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
    AuthError
)


def test_password_hashing():
    """Test password hashing and verification"""
    password = "secure_password_123"
    hashed = hash_password(password)
    
    assert hashed != password
    assert len(hashed) > 20
    assert verify_password(password, hashed)
    assert not verify_password("wrong_password", hashed)


def test_create_access_token():
    """Test JWT access token creation"""
    token = create_access_token(
        user_id=1,
        cnpj="09117117000124",
        nome="Test User",
        role="admin"
    )
    
    assert isinstance(token, str)
    assert len(token) > 20
    
    payload = decode_token(token)
    assert payload['user_id'] == 1
    assert payload['cnpj'] == "09117117000124"
    assert payload['nome'] == "Test User"
    assert payload['role'] == "admin"
    assert payload['type'] == "access"


def test_create_refresh_token():
    """Test JWT refresh token creation"""
    token = create_refresh_token(
        user_id=1,
        cnpj="09117117000124"
    )
    
    payload = decode_token(token)
    assert payload['user_id'] == 1
    assert payload['cnpj'] == "09117117000124"
    assert payload['type'] == "refresh"


def test_invalid_token():
    """Test invalid token handling"""
    with pytest.raises(AuthError):
        decode_token("invalid_token_string")


def test_expired_token():
    """Test expired token (would need time manipulation)"""
    # This would require freezegun or similar to test properly
    pass

