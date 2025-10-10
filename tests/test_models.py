"""
Tests for Pydantic models
"""
import pytest
from pydantic import ValidationError
from backend.models import (
    UserCreate,
    UserLogin,
    HistoryCreate,
    ProposalPDFRequest,
    ProposalEmailRequest,
    ProductItem
)


def test_user_create_valid():
    """Test valid user creation"""
    user = UserCreate(
        cnpj="09117117000124",
        nome="Test User",
        role="admin"
    )
    assert user.cnpj == "09117117000124"
    assert user.nome == "Test User"
    assert user.role == "admin"


def test_user_create_cnpj_formatting():
    """Test CNPJ formatting"""
    user = UserCreate(
        cnpj="09.117.117/0001-24",
        nome="Test User"
    )
    # Should strip formatting
    assert user.cnpj == "09117117000124"


def test_user_create_invalid_cnpj():
    """Test invalid CNPJ"""
    with pytest.raises(ValidationError):
        UserCreate(
            cnpj="123",
            nome="Test User"
        )


def test_user_create_empty_nome():
    """Test empty name validation"""
    with pytest.raises(ValidationError):
        UserCreate(
            cnpj="09117117000124",
            nome=""
        )


def test_product_item():
    """Test product item model"""
    product = ProductItem(
        id="tp001",
        nome="Test Product",
        descricao="Test description"
    )
    assert product.id == "tp001"
    assert product.nome == "Test Product"


def test_history_create():
    """Test history creation model"""
    history = HistoryCreate(
        cnpj="09117117000124",
        pessoa="Test User",
        nome="Test Proposal",
        acao="download",
        produtos=[
            ProductItem(nome="Product 1"),
            ProductItem(nome="Product 2")
        ]
    )
    assert history.acao == "download"
    assert len(history.produtos) == 2


def test_history_too_many_products():
    """Test product limit validation"""
    with pytest.raises(ValidationError):
        HistoryCreate(
            cnpj="09117117000124",
            pessoa="Test",
            nome="Test",
            acao="download",
            produtos=[ProductItem(nome=f"P{i}") for i in range(101)]
        )


def test_email_request_valid():
    """Test email request validation"""
    request = ProposalEmailRequest(
        cnpj="09117117000124",
        pessoa="Test",
        nome="Proposal",
        produtos=[ProductItem(nome="Product 1")],
        to="test@example.com"
    )
    assert request.to == "test@example.com"


def test_email_request_invalid_email():
    """Test invalid email validation"""
    with pytest.raises(ValidationError):
        ProposalEmailRequest(
            cnpj="09117117000124",
            pessoa="Test",
            nome="Proposal",
            produtos=[ProductItem(nome="Product 1")],
            to="invalid-email"
        )

