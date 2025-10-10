"""
Pytest configuration and fixtures
"""
import pytest
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


@pytest.fixture
def app():
    """Flask app fixture"""
    from backend.app import app
    app.config['TESTING'] = True
    return app


@pytest.fixture
def client(app):
    """Flask test client"""
    return app.test_client()


@pytest.fixture
def auth_headers():
    """Authentication headers with valid JWT"""
    from backend.auth import create_access_token
    token = create_access_token(
        user_id=1,
        cnpj="09117117000124",
        nome="Test User",
        role="admin"
    )
    return {
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json'
    }


@pytest.fixture
def mock_db(monkeypatch):
    """Mock database connection"""
    class MockCursor:
        def __init__(self):
            self.rowcount = 1
            self.lastrowid = 1
        
        def execute(self, *args, **kwargs):
            pass
        
        def fetchone(self):
            return {'id': 1, 'cnpj': '09117117000124', 'nome': 'Test User', 'role': 'admin'}
        
        def fetchall(self):
            return []
        
        def close(self):
            pass
    
    class MockConnection:
        def cursor(self, *args, **kwargs):
            return MockCursor()
        
        def commit(self):
            pass
        
        def rollback(self):
            pass
        
        def close(self):
            pass
    
    def mock_get_connection(*args, **kwargs):
        return MockConnection()
    
    monkeypatch.setattr('backend.database.get_connection', mock_get_connection)


@pytest.fixture
def sample_products():
    """Sample product data"""
    return [
        {
            "id": "tp001",
            "nome": "Transmissor de Pressão TP-3051",
            "categoria": "transmissores",
            "preco": "R$ 2.890,00",
            "descricao": "Transmissor de pressão diferencial"
        }
    ]

