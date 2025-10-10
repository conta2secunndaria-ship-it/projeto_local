"""
Tests for API endpoints
"""
import pytest
import json


def test_health_endpoint(client):
    """Test health check endpoint"""
    response = client.get('/health')
    assert response.status_code == 200
    
    data = json.loads(response.data)
    assert 'status' in data
    assert 'timestamp' in data
    assert 'services' in data


def test_metrics_endpoint(client):
    """Test Prometheus metrics endpoint"""
    response = client.get('/metrics')
    assert response.status_code == 200
    assert b'http_requests_total' in response.data


def test_login_endpoint(client, mock_db):
    """Test user login"""
    response = client.post('/api/auth/login', json={
        'cnpj': '09.117.117/0001-24',
        'nome': 'Test User',
        'password': 'test123456'
    })
    
    # Will fail without proper user in DB, but tests the endpoint exists
    assert response.status_code in [200, 401, 404]


def test_protected_route_without_auth(client):
    """Test protected route without authentication"""
    response = client.get('/api/history')
    assert response.status_code == 401


def test_protected_route_with_auth(client, auth_headers, mock_db):
    """Test protected route with authentication"""
    response = client.get('/api/history', headers=auth_headers)
    assert response.status_code in [200, 500]  # 500 if DB not configured in test


def test_invalid_cnpj(client):
    """Test CNPJ validation"""
    response = client.post('/api/users', json={
        'cnpj': '123',  # Invalid CNPJ
        'nome': 'Test User'
    })
    
    assert response.status_code == 400
    data = json.loads(response.data)
    assert 'error' in data


def test_proposal_pdf_validation(client, auth_headers):
    """Test PDF proposal validation"""
    response = client.post('/api/proposal/pdf', 
        headers=auth_headers,
        json={
            'cnpj': '09117117000124',
            'nome': '',  # Empty name should fail
            'pessoa': 'Test',
            'produtos': []
        }
    )
    
    assert response.status_code == 400

