"""
JWT Authentication and Authorization module
"""
import jwt
import bcrypt
from datetime import datetime, timedelta
from functools import wraps
from typing import Optional, List, Callable
from flask import request, jsonify, g
from .config import settings


class AuthError(Exception):
    """Custom authentication error"""
    def __init__(self, message: str, status_code: int = 401):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


def hash_password(password: str) -> str:
    """Hash a password using bcrypt"""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


def verify_password(password: str, hashed: str) -> bool:
    """Verify a password against its hash"""
    try:
        return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
    except Exception:
        return False


def create_access_token(
    user_id: int,
    cnpj: str,
    nome: str,
    role: str = "sales"
) -> str:
    """Create JWT access token"""
    now = datetime.utcnow()
    payload = {
        "user_id": user_id,
        "cnpj": cnpj,
        "nome": nome,
        "role": role,
        "type": "access",
        "iat": now,
        "exp": now + timedelta(seconds=settings.JWT_ACCESS_TOKEN_EXPIRES)
    }
    print(f"🔑 Creating access token with payload: {payload}")
    token = jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    print(f"🔑 Generated token: {token[:50]}...")
    return token


def create_refresh_token(user_id: int, cnpj: str) -> str:
    """Create JWT refresh token"""
    now = datetime.utcnow()
    payload = {
        "user_id": user_id,
        "cnpj": cnpj,
        "type": "refresh",
        "iat": now,
        "exp": now + timedelta(seconds=settings.JWT_REFRESH_TOKEN_EXPIRES)
    }
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_token(token: str) -> dict:
    """Decode and validate JWT token"""
    try:
        print(f"🔍 Decoding token with secret: {settings.JWT_SECRET_KEY[:10]}...")
        print(f"🔍 Using algorithm: {settings.JWT_ALGORITHM}")
        
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM]
        )
        print(f"✅ Token decoded successfully: {payload}")
        return payload
    except jwt.ExpiredSignatureError as e:
        print(f"❌ Token expired: {e}")
        raise AuthError("Token expirado", 401)
    except jwt.InvalidTokenError as e:
        print(f"❌ Invalid token: {e}")
        raise AuthError("Token inválido", 401)


def get_token_from_header() -> Optional[str]:
    """Extract token from Authorization header"""
    auth_header = request.headers.get('Authorization', '')
    print(f"🔍 Authorization header: {auth_header}")
    
    if not auth_header:
        print("❌ No Authorization header found")
        return None
    
    parts = auth_header.split()
    print(f"🔍 Header parts: {parts}")
    
    if len(parts) != 2 or parts[0].lower() != 'bearer':
        print(f"❌ Invalid header format: {parts}")
        return None
    
    token = parts[1]
    print(f"🔍 Extracted token: {token[:20]}...")
    return token


def require_auth(roles: Optional[List[str]] = None) -> Callable:
    """
    Decorator to require authentication and optionally specific roles
    
    Usage:
        @require_auth()  # Any authenticated user
        @require_auth(roles=["admin"])  # Only admins
        @require_auth(roles=["admin", "sales"])  # Admins or sales
    """
    def decorator(f: Callable) -> Callable:
        @wraps(f)
        def decorated_function(*args, **kwargs):
            token = get_token_from_header()
            
            if not token:
                print(f"❌ No token provided for {f.__name__}")
                return jsonify({"error": "Token não fornecido"}), 401
            
            try:
                payload = decode_token(token)
                print(f"🔍 Token payload for {f.__name__}: {payload}")
                
                # Verify token type
                if payload.get("type") != "access":
                    print(f"❌ Invalid token type for {f.__name__}: {payload.get('type')}")
                    return jsonify({"error": "Token inválido"}), 401
                
                # Check role if specified
                if roles:
                    user_role = payload.get("role", "viewer")
                    print(f"🔍 User role: {user_role}, Required roles: {roles}")
                    if user_role not in roles:
                        print(f"❌ Role denied for {f.__name__}: {user_role} not in {roles}")
                        return jsonify({
                            "error": "Permissão negada",
                            "required_roles": roles,
                            "user_role": user_role
                        }), 403
                
                # Store user info in Flask g object
                g.user = {
                    "user_id": payload.get("user_id"),
                    "cnpj": payload.get("cnpj"),
                    "nome": payload.get("nome"),
                    "role": payload.get("role", "viewer")
                }
                
                return f(*args, **kwargs)
                
            except AuthError as e:
                print(f"❌ AuthError in {f.__name__}: {e.message}")
                return jsonify({"error": e.message}), e.status_code
            except Exception as e:
                error_msg = str(e)
                error_type = type(e).__name__
                print(f"❌ Unexpected error in {f.__name__}: {error_type}: {error_msg}")
                import traceback
                traceback.print_exc()
                return jsonify({"error": "Erro de autenticação", "details": f"{error_type}: {error_msg}"}), 401
        
        return decorated_function
    return decorator


def optional_auth() -> Callable:
    """
    Decorator that extracts user info if token is present, but doesn't require it
    """
    def decorator(f: Callable) -> Callable:
        @wraps(f)
        def decorated_function(*args, **kwargs):
            token = get_token_from_header()
            
            if token:
                try:
                    payload = decode_token(token)
                    if payload.get("type") == "access":
                        g.user = {
                            "user_id": payload.get("user_id"),
                            "cnpj": payload.get("cnpj"),
                            "nome": payload.get("nome"),
                            "role": payload.get("role", "viewer")
                        }
                except Exception:
                    pass  # Ignore invalid tokens for optional auth
            
            return f(*args, **kwargs)
        
        return decorated_function
    return decorator


def get_current_user() -> Optional[dict]:
    """Get current authenticated user from Flask g"""
    return getattr(g, 'user', None)


def check_resource_access(resource_cnpj: str, allow_admin_override: bool = True) -> bool:
    """
    Check if current user can access a resource by CNPJ
    
    Args:
        resource_cnpj: CNPJ of the resource being accessed
        allow_admin_override: If True, admins can access any resource
    
    Returns:
        True if user can access, False otherwise
    """
    user = get_current_user()
    if not user:
        return False
    
    # Admin override
    if allow_admin_override and user.get("role") == "admin":
        return True
    
    # User can access their own resources
    return user.get("cnpj") == resource_cnpj

