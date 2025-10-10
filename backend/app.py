"""
Qualitec Backend API - Production Ready
Flask application with JWT auth, validation, monitoring, and async tasks
"""
import os
import re
import json
import time
from io import BytesIO
from datetime import datetime
from typing import Optional
from functools import wraps

from flask import Flask, request, jsonify, Response, send_from_directory, g
from flask_cors import CORS
from pydantic import ValidationError
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white, black
from reportlab.lib.units import mm

# Internal imports
from .config import settings
from .database import init_database, get_db_cursor
from .auth import (
    require_auth, optional_auth, create_access_token, create_refresh_token,
    verify_password, hash_password, decode_token, get_current_user, check_resource_access
)
from .models import (
    UserCreate, UserLogin, TokenResponse, TokenRefresh,
    HistoryCreate, ProposalPDFRequest, ProposalEmailRequest,
    TaskStatusResponse, HealthCheckResponse
)
from .monitoring import (
    get_health_status, metrics_endpoint, RequestMonitor,
    pdf_generation_count, email_sent_count, request_count
)
from .email_service import EmailService
from .tasks import generate_pdf_task, send_email_task

# Flask app initialization
app = Flask(__name__)
app.config['JSON_SORT_KEYS'] = False

# CORS configuration - Allow all origins in development
CORS(app, resources={
    r"/*": {
        "origins": "*",  # Allow all origins in development
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization", "X-Requested-With"],
        "expose_headers": ["Content-Disposition"],
        "supports_credentials": False
    }
})


# -------------------------
# Security & Rate Limiting
# -------------------------

# IP ban list (in production, use Redis)
BANNED_IPS = set()
IP_VIOLATION_COUNTS = {}

def is_banned(ip: str) -> bool:
    """Check if IP is banned"""
    return ip in BANNED_IPS

def record_violation(ip: str, threshold: int = 10):
    """Record IP violation and ban if threshold exceeded"""
    IP_VIOLATION_COUNTS[ip] = IP_VIOLATION_COUNTS.get(ip, 0) + 1
    if IP_VIOLATION_COUNTS[ip] >= threshold:
        BANNED_IPS.add(ip)
        print(f"🚫 IP banned: {ip} (violations: {IP_VIOLATION_COUNTS[ip]})")

def get_client_ip():
    """Get client IP with proxy support"""
    fwd = request.headers.get('X-Forwarded-For')
    if fwd:
        return fwd.split(',')[0].strip()
    return request.remote_addr or 'unknown'


# Enhanced rate limiting with tracking
RATE_LIMIT_STATE = {}

def enforce_rate_limit(bucket: str, max_requests: int = 120, window_seconds: int = 60):
    """Enhanced rate limiting with violation tracking"""
    if not settings.RATE_LIMIT_ENABLED:
        return True, None
    
    ip = get_client_ip()
    
    # Check if banned
    if is_banned(ip):
        return False, (jsonify({'error': 'IP banned due to abuse'}), 403)
    
    now = time.time()
    key = f"{ip}:{bucket}"
    timestamps = RATE_LIMIT_STATE.get(key, [])
    timestamps = [t for t in timestamps if now - t < window_seconds]
    
    if len(timestamps) >= max_requests:
        record_violation(ip)
        resp = jsonify({'error': 'Too Many Requests'})
        resp.status_code = 429
        resp.headers['Retry-After'] = str(int(window_seconds))
        RATE_LIMIT_STATE[key] = timestamps
        return False, (resp, 429)
    
    timestamps.append(now)
    RATE_LIMIT_STATE[key] = timestamps
    return True, None


# -------------------------
# Security Headers Middleware
# -------------------------

@app.after_request
def add_security_headers(resp):
    """Add security headers to all responses"""
    resp.headers['X-Content-Type-Options'] = 'nosniff'
    resp.headers['X-Frame-Options'] = 'DENY'
    resp.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
    resp.headers['X-XSS-Protection'] = '1; mode=block'
    
    if settings.is_production:
        resp.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
        # CSP is set in nginx-prod.conf for better control
    
    return resp


# -------------------------
# Request Logging & Audit
# -------------------------

def audit_log(action: str, resource_type: str = None, resource_id: str = None, details: dict = None):
    """Log security-relevant actions"""
    user = get_current_user()
    ip = get_client_ip()
    user_agent = request.headers.get('User-Agent', '')
    
    try:
        with get_db_cursor() as (conn, cur):
            cur.execute(
                """
                INSERT INTO audit_log 
                (user_id, cnpj, action, resource_type, resource_id, ip_address, user_agent, details)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    user.get('user_id') if user else None,
                    user.get('cnpj') if user else None,
                    action,
                    resource_type,
                    resource_id,
                    ip,
                    user_agent[:1000],  # Limit length
                    json.dumps(details) if details else None
                )
            )
    except Exception as e:
        print(f"Audit log error: {e}")


# -------------------------
# Health & Monitoring
# -------------------------

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    status = get_health_status()
    status_code = 200 if status['status'] == 'healthy' else 503
    return jsonify(status), status_code


@app.route('/metrics', methods=['GET'])
def metrics():
    """Prometheus metrics endpoint"""
    return metrics_endpoint()


# -------------------------
# Authentication Endpoints
# -------------------------

@app.route('/api/auth/register', methods=['POST'])
def register():
    """Register new user"""
    ok, rl_resp = enforce_rate_limit('POST:/api/auth/register', 10, 60)
    if not ok:
        return rl_resp
    
    try:
        data = UserCreate(**request.get_json())
    except ValidationError as e:
        return jsonify({'error': 'Validation error', 'details': e.errors()}), 400
    
    # Hash password if provided
    password_hash = None
    if data.password:
        password_hash = hash_password(data.password)
    
    try:
        with get_db_cursor() as (conn, cur):
            cur.execute(
                """
                INSERT INTO users (cnpj, nome, password_hash, role)
                VALUES (%s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE 
                    nome = VALUES(nome),
                    password_hash = COALESCE(VALUES(password_hash), password_hash),
                    role = VALUES(role),
                    updated_at = NOW()
                """,
                (data.cnpj, data.nome, password_hash, data.role)
            )
            user_id = cur.lastrowid
        
        audit_log('user_register', 'user', str(user_id))
        return jsonify({'status': 'ok', 'user_id': user_id}), 201
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/auth/login', methods=['POST'])
def login():
    """User login with JWT"""
    ok, rl_resp = enforce_rate_limit('POST:/api/auth/login', 5, 60)
    if not ok:
        return rl_resp
    
    try:
        data = UserLogin(**request.get_json())
    except ValidationError as e:
        return jsonify({'error': 'Validation error', 'details': e.errors()}), 400
    
    try:
        with get_db_cursor() as (conn, cur):
            cur.execute(
                """
                SELECT id, cnpj, nome, password_hash, role, is_active
                FROM users
                WHERE cnpj = %s
                """,
                (data.cnpj,)
            )
            user = cur.fetchone()
        
        if not user:
            audit_log('login_failed', details={'cnpj': data.cnpj, 'reason': 'user_not_found'})
            return jsonify({'error': 'Usuário não encontrado'}), 404
        
        if not user['is_active']:
            audit_log('login_failed', details={'cnpj': data.cnpj, 'reason': 'inactive'})
            return jsonify({'error': 'Usuário inativo'}), 403
        
        # Verify password if set
        if user['password_hash']:
            if not data.password:
                return jsonify({'error': 'Senha obrigatória'}), 401
            if not verify_password(data.password, user['password_hash']):
                audit_log('login_failed', details={'cnpj': data.cnpj, 'reason': 'wrong_password'})
                record_violation(get_client_ip())
                return jsonify({'error': 'Senha incorreta'}), 401
        
        # Create tokens
        access_token = create_access_token(
            user_id=user['id'],
            cnpj=user['cnpj'],
            nome=user['nome'],
            role=user['role']
        )
        refresh_token = create_refresh_token(
            user_id=user['id'],
            cnpj=user['cnpj']
        )
        
        audit_log('login_success', 'user', str(user['id']))
        
        return jsonify({
            'access_token': access_token,
            'refresh_token': refresh_token,
            'token_type': 'bearer',
            'expires_in': settings.JWT_ACCESS_TOKEN_EXPIRES,
            'user': {
                'id': user['id'],
                'cnpj': user['cnpj'],
                'nome': user['nome'],
                'role': user['role']
            }
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/auth/simple-login', methods=['POST'])
def simple_login():
    """Simple login/register for compatibility (CNPJ + nome only, no password)"""
    ok, rl_resp = enforce_rate_limit('POST:/api/auth/simple-login', 20, 60)
    if not ok:
        return rl_resp
    
    data = request.get_json(silent=True)
    if not data:
        return jsonify({'error': 'JSON inválido'}), 400
    
    cnpj = data.get('cnpj', '') if isinstance(data.get('cnpj'), str) else ''
    cnpj = re.sub(r'\D', '', cnpj)  # Remove non-digits
    nome = (data.get('nome') or '').strip()
    
    if not cnpj or len(cnpj) != 14:
        return jsonify({'error': 'CNPJ inválido (14 dígitos)'}), 400
    if not nome:
        return jsonify({'error': 'Nome obrigatório'}), 400
    
    try:
        with get_db_cursor() as (conn, cur):
            # Check if user exists
            cur.execute("SELECT id, cnpj, nome, role FROM users WHERE cnpj = %s", (cnpj,))
            user = cur.fetchone()
            
            if not user:
                # Create new user with 'sales' role by default
                cur.execute(
                    """
                    INSERT INTO users (cnpj, nome, role, is_active, password_hash)
                    VALUES (%s, %s, %s, TRUE, NULL)
                    """,
                    (cnpj, nome, 'sales')
                )
                conn.commit()
                user_id = cur.lastrowid
                role = 'sales'
                audit_log('user_created', details={'cnpj': cnpj, 'nome': nome, 'method': 'simple_login'})
            else:
                user_id = user['id']
                role = user['role']
                nome = user['nome']  # Use existing name
                # Update name if different
                if user['nome'] != nome:
                    cur.execute("UPDATE users SET nome = %s WHERE id = %s", (nome, user_id))
                    conn.commit()
        
        # Create tokens
        access_token = create_access_token(
            user_id=user_id,
            cnpj=cnpj,
            nome=nome,
            role=role
        )
        refresh_token = create_refresh_token(
            user_id=user_id,
            cnpj=cnpj
        )
        
        audit_log('simple_login_success', details={'cnpj': cnpj, 'user_id': user_id})
        
        return jsonify({
            'access_token': access_token,
            'refresh_token': refresh_token,
            'token_type': 'Bearer',
            'user': {
                'id': user_id,
                'cnpj': cnpj,
                'nome': nome,
                'role': role
            }
        }), 200
        
    except Exception as e:
        print(f"Error in simple_login: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/auth/refresh', methods=['POST'])
def refresh():
    """Refresh access token"""
    try:
        data = TokenRefresh(**request.get_json())
        payload = decode_token(data.refresh_token)
        
        if payload.get('type') != 'refresh':
            return jsonify({'error': 'Invalid token type'}), 401
        
        # Get user from DB
        with get_db_cursor() as (conn, cur):
            cur.execute("SELECT id, cnpj, nome, role FROM users WHERE id = %s AND is_active = TRUE",
                       (payload['user_id'],))
            user = cur.fetchone()
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Create new access token
        access_token = create_access_token(
            user_id=user['id'],
            cnpj=user['cnpj'],
            nome=user['nome'],
            role=user['role']
        )
        
        return jsonify({
            'access_token': access_token,
            'token_type': 'bearer',
            'expires_in': settings.JWT_ACCESS_TOKEN_EXPIRES
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 401


@app.route('/api/auth/me', methods=['GET'])
@require_auth()
def get_me():
    """Get current user info"""
    user = get_current_user()
    return jsonify(user), 200


# -------------------------
# Users Endpoints
# -------------------------

@app.route('/api/users', methods=['GET'])
@require_auth(roles=["admin"])
def list_users():
    """List users (admin only)"""
    try:
        with get_db_cursor() as (conn, cur):
            cnpj = request.args.get('cnpj')
            if cnpj:
                cnpj_digits = re.sub(r'\D', '', cnpj)
                cur.execute(
                    "SELECT id, cnpj, nome, role, is_active, created_at FROM users WHERE cnpj = %s",
                    (cnpj_digits,)
                )
            else:
                cur.execute("SELECT id, cnpj, nome, role, is_active, created_at FROM users ORDER BY created_at DESC")
            
            rows = cur.fetchall()
            return jsonify(rows), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# -------------------------
# History Endpoints
# -------------------------

@app.route('/api/history', methods=['POST'])
@require_auth(roles=["admin", "sales"])
def create_history():
    """Create history entry"""
    ok, rl_resp = enforce_rate_limit('POST:/api/history', 30, 60)
    if not ok:
        return rl_resp
    
    try:
        data = HistoryCreate(**request.get_json())
    except ValidationError as e:
        return jsonify({'error': 'Validation error', 'details': e.errors()}), 400
    
    # Check resource access
    user = get_current_user()
    if not check_resource_access(data.cnpj):
        return jsonify({'error': 'Access denied'}), 403
    
    try:
        with get_db_cursor() as (conn, cur):
            cur.execute(
                """
                INSERT INTO history (cnpj, pessoa, nome, acao, produtos)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (data.cnpj, data.pessoa, data.nome, data.acao, json.dumps([p.model_dump() for p in data.produtos]))
            )
            history_id = cur.lastrowid
        
        audit_log('history_create', 'history', str(history_id))
        return jsonify({'status': 'ok', 'id': history_id}), 201
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/history', methods=['GET'])
@require_auth()
def list_history():
    """List history with filters"""
    ok, rl_resp = enforce_rate_limit('GET:/api/history', 120, 60)
    if not ok:
        return rl_resp
    
    user = get_current_user()
    
    try:
        with get_db_cursor() as (conn, cur):
            cnpj = request.args.get('cnpj')
            acao = request.args.get('acao')
            q = request.args.get('q', '').strip()
            date_from = request.args.get('from')
            date_to = request.args.get('to')
            
            try:
                limit = max(1, min(100, int(request.args.get('limit', '20'))))
                offset = max(0, int(request.args.get('offset', '0')))
            except ValueError:
                limit, offset = 20, 0
            
            where_parts = []
            params = []
            
            # Access control: non-admins can only see their own data
            if user['role'] != 'admin':
                where_parts.append("cnpj = %s")
                params.append(user['cnpj'])
            elif cnpj:
                cnpj_digits = re.sub(r'\D', '', cnpj)
                where_parts.append("cnpj = %s")
                params.append(cnpj_digits)
            
            if acao in ('download', 'email'):
                where_parts.append("acao = %s")
                params.append(acao)
            
            if date_from and re.match(r'^\d{4}-\d{2}-\d{2}$', date_from):
                where_parts.append("created_at >= %s")
                params.append(f"{date_from} 00:00:00")
            
            if date_to and re.match(r'^\d{4}-\d{2}-\d{2}$', date_to):
                where_parts.append("created_at <= %s")
                params.append(f"{date_to} 23:59:59")
            
            if q:
                like = f"%{q.lower()}%"
                where_parts.append("(LOWER(nome) LIKE %s OR LOWER(pessoa) LIKE %s)")
                params.extend([like, like])
            
            where_clause = f" WHERE {' AND '.join(where_parts)}" if where_parts else ""
            
            # Count
            cur.execute(f"SELECT COUNT(*) AS total FROM history{where_clause}", tuple(params))
            total = cur.fetchone()['total']
            
            # Fetch
            cur.execute(
                f"""
                SELECT id, cnpj, pessoa, nome, acao, produtos, created_at
                FROM history{where_clause}
                ORDER BY created_at DESC
                LIMIT %s OFFSET %s
                """,
                tuple(params + [limit, offset])
            )
            rows = cur.fetchall()
            
            # Parse JSON
            for r in rows:
                if isinstance(r.get('produtos'), str):
                    try:
                        r['produtos'] = json.loads(r['produtos'])
                    except Exception:
                        r['produtos'] = []
            
            return jsonify({
                'items': rows,
                'total': total,
                'limit': limit,
                'offset': offset
            }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/history/<int:item_id>', methods=['GET'])
@require_auth()
def get_history_item(item_id: int):
    """Get single history item"""
    try:
        with get_db_cursor() as (conn, cur):
            cur.execute(
                "SELECT id, cnpj, pessoa, nome, acao, produtos, created_at FROM history WHERE id = %s",
                (item_id,)
            )
            row = cur.fetchone()
        
        if not row:
            return jsonify({'error': 'Not found'}), 404
        
        # Access control
        if not check_resource_access(row['cnpj']):
            return jsonify({'error': 'Access denied'}), 403
        
        # Parse JSON
        if isinstance(row.get('produtos'), str):
            try:
                row['produtos'] = json.loads(row['produtos'])
            except Exception:
                row['produtos'] = []
        
        return jsonify(row), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# -------------------------
# PDF Generation
# -------------------------

def sanitize_filename(name: str) -> str:
    """Sanitize filename for safe storage"""
    safe = re.sub(r'[^A-Za-z0-9._-]+', '_', str(name or ''))
    return safe.strip('_') or 'proposta'


def generate_proposal_pdf(cnpj: str, nome: str, pessoa: str, produtos: list) -> bytes:
    """
    Gera PDF padronizado da proposta comercial com logotipo Qualitec.
    Retorna o conteúdo do PDF em bytes.
    """
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    width, height = A4

    # Configurações de layout
    brand_blue = HexColor('#1E4B8E')
    left_margin = 20 * mm
    right_margin = 20 * mm
    usable_width = width - left_margin - right_margin
    y = height - 25 * mm
    line_height = 10

    # Caminho da logo (ajuste conforme sua estrutura)
    logo_path = os.path.join(os.path.dirname(__file__), "logo.png")
    if not os.path.exists(logo_path):
        # fallback: tenta na pasta 'media/products'
        alt_path = os.path.join(os.path.dirname(__file__), "media", "products", "logo.png")
        logo_path = alt_path if os.path.exists(alt_path) else None

    # Helpers -----------------------------------------------------------------
    def nl(lines=1):
        nonlocal y
        y -= line_height * lines
        if y < 30 * mm:
            draw_footer()
            c.showPage()
            y = height - 25 * mm
            draw_header()

    def draw_kv(label, value):
        nonlocal y
        if not value:
            return
        label_text = f"{label}: "
        text = c.beginText()
        text.setTextOrigin(left_margin, y)
        text.setFont("Helvetica-Bold", 9)
        text.textOut(label_text)
        text.setFont("Helvetica", 9)
        words = str(value).split()
        line = ""
        current_x = left_margin + c.stringWidth(label_text, "Helvetica-Bold", 9)
        for w in words:
            test = (line + " " + w).strip()
            if c.stringWidth(test, "Helvetica", 9) + (current_x - left_margin) > usable_width:
                text.textLine(line)
                y -= line_height
                text = c.beginText()
                text.setTextOrigin(left_margin, y)
                line = w
                current_x = left_margin
            else:
                line = test
        if line:
            text.textLine(line)
            y -= line_height
        c.drawText(text)

    def draw_header():
        # Faixa azul
        c.setFillColor(brand_blue)
        c.rect(0, height - 40, width, 40, stroke=0, fill=1)

        # Logo (se existir)
        if logo_path and os.path.exists(logo_path):
            try:
                logo_height = 28  # altura máxima
                logo_width = 80   # largura aproximada
                c.drawImage(
                    logo_path,
                    left_margin,
                    height - 35,
                    width=logo_width,
                    height=logo_height,
                    preserveAspectRatio=True,
                    mask='auto'
                )
            except Exception as e:
                print(f"[WARN] Erro ao desenhar logo: {e}")

        # Nome da empresa no cabeçalho
        c.setFillColor(white)
        c.setFont("Helvetica-Bold", 14)
        c.drawString(left_margin + 90, height - 25, "QUALITEC - INSTRUMENTOS DE MEDIÇÃO")

        # Dados da empresa
        c.setFillColor(black)
        c.setFont("Helvetica", 9)
        base_y = height - 55
        c.drawString(left_margin, base_y, "Rua Fazenda Monte Alegre, 367")
        c.drawString(left_margin, base_y - 12, "05160-060 – São Paulo - SP – Brasil")
        c.drawString(left_margin, base_y - 24, "CNPJ: 09.117.117/0001-24")

        # Contato (lado direito)
        c.setFont("Helvetica-Bold", 10)
        c.drawString(width - 190, base_y, "CONTATO:")
        c.setFont("Helvetica", 9)
        c.drawString(width - 190, base_y - 12, "Marco A. Casmalla")
        c.drawString(width - 190, base_y - 24, "+55 11 99918-4979")
        c.drawString(width - 190, base_y - 36, "marco@qualitec.ind.br")

        # Data/Hora canto superior direito
        now = datetime.now().strftime("%d/%m/%Y, %H:%M")
        c.setFont("Helvetica", 9)
        ts = f"Data/Hora: {now}"
        c.drawRightString(width - right_margin, height - 12, ts)

    def draw_footer():
        footer_text = "© Copyright by QUALITEC: A reprodução deste documento é proibida"
        c.setFont("Helvetica", 8)
        c.setFillColor(black)
        w_text = c.stringWidth(footer_text, "Helvetica", 8)
        c.drawString((width - w_text) / 2, 15 * mm, footer_text)

    # -------------------------------------------------------------------------
    draw_header()
    y = height - 90

    c.setFont("Helvetica-Bold", 11)
    c.drawString(left_margin, y, f"{nome}")
    nl()
    draw_kv("CNPJ", cnpj)
    draw_kv("Responsável", pessoa)
    nl(2)

    # Lista de produtos
    if produtos:
        c.setFont("Helvetica-Bold", 11)
        c.drawString(left_margin, y, "Produtos:")
        nl()
        for idx, p in enumerate(produtos, 1):
            nome_item = (
                p.get("name") or p.get("nome") or p.get("descricao") or f"Produto {idx}"
            )
            c.setFont("Helvetica-Bold", 10)
            c.drawString(left_margin, y, f"{nome_item}")
            nl()
            filters = p.get("filters") or {}
            if filters and isinstance(filters, dict):
                for label, value in filters.items():
                    if value:
                        draw_kv(label.replace("_", " ").title(), value)
            nl()
    else:
        draw_kv("Produtos", "Nenhum produto informado.")

    draw_footer()
    c.save()
    pdf_bytes = buf.getvalue()
    buf.close()
    return pdf_bytes


@app.route('/api/proposal/pdf', methods=['POST'])
@require_auth(roles=["admin", "sales"])
def proposal_pdf():
    """Generate PDF proposal (async with Celery)"""
    # DEBUG: Log request details
    print(f"🔍 DEBUG proposal_pdf - Headers: {dict(request.headers)}")
    print(f"🔍 DEBUG proposal_pdf - Raw data: {request.get_data()}")
    print(f"🔍 DEBUG proposal_pdf - Content-Type: {request.content_type}")
    
    ok, rl_resp = enforce_rate_limit('POST:/api/proposal/pdf', 30, 60)
    if not ok:
        return rl_resp
    
    try:
        json_data = request.get_json()
        print(f"🔍 DEBUG proposal_pdf - JSON data: {json_data}")
        data = ProposalPDFRequest(**json_data)
    except ValidationError as e:
        print(f"❌ DEBUG proposal_pdf - Validation error: {e.errors()}")
        return jsonify({'error': 'Validation error', 'details': e.errors()}), 400
    except Exception as e:
        print(f"❌ DEBUG proposal_pdf - JSON parsing error: {e}")
        return jsonify({'error': 'JSON parsing error', 'details': str(e)}), 400
    
    # Check access
    if not check_resource_access(data.cnpj):
        return jsonify({'error': 'Access denied'}), 403
    
    user = get_current_user()
    
    # Queue task
    task = generate_pdf_task.delay(
        cnpj_digits=data.cnpj,
        nome=data.nome,
        pessoa=data.pessoa,
        produtos=[p.model_dump() for p in data.produtos],
        user_id=user['user_id']
    )
    
    pdf_generation_count.labels(status='queued').inc()
    audit_log('pdf_generate', 'proposal', data.nome, {'task_id': task.id})
    
    return jsonify({
        'task_id': task.id,
        'status': 'pending',
        'message': 'PDF generation queued'
    }), 202


@app.route('/api/proposal/pdf/sync', methods=['POST'])
@require_auth(roles=["admin", "sales"])
def proposal_pdf_sync():
    """Generate PDF synchronously (for backward compatibility)"""
    ok, rl_resp = enforce_rate_limit('POST:/api/proposal/pdf/sync', 20, 60)
    if not ok:
        return rl_resp
    
    try:
        data = ProposalPDFRequest(**request.get_json())
    except ValidationError as e:
        return jsonify({'error': 'Validation error', 'details': e.errors()}), 400
    
    if not check_resource_access(data.cnpj):
        return jsonify({'error': 'Access denied'}), 403
    
    pdf_bytes = generate_proposal_pdf(data.cnpj, data.nome, data.pessoa, [p.model_dump() for p in data.produtos])
    filename = f"Proposta-{sanitize_filename(data.nome)}.pdf"
    
    # Save to disk
    try:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        save_dir = os.path.join(base_dir, 'generated')
        os.makedirs(save_dir, exist_ok=True)
        ts = time.strftime('%Y%m%d-%H%M%S')
        save_name = f"Proposta-{sanitize_filename(data.nome)}-{ts}.pdf"
        with open(os.path.join(save_dir, save_name), 'wb') as f:
            f.write(pdf_bytes)
    except Exception as e:
        print(f"Error saving PDF: {e}")
    
    pdf_generation_count.labels(status='success').inc()
    audit_log('pdf_generate_sync', 'proposal', data.nome)
    
    resp = Response(pdf_bytes, mimetype='application/pdf')
    resp.headers['Content-Disposition'] = f'attachment; filename="{filename}"'
    return resp


@app.route('/api/tasks/<task_id>', methods=['GET'])
@require_auth()
def get_task_status(task_id: str):
    """Get Celery task status"""
    try:
        with get_db_cursor() as (conn, cur):
            cur.execute(
                "SELECT task_id, task_name, status, result, error, created_at FROM celery_tasks WHERE task_id = %s",
                (task_id,)
            )
            task = cur.fetchone()
        
        if not task:
            return jsonify({'error': 'Task not found'}), 404
        
        # Parse result JSON
        if isinstance(task.get('result'), str):
            try:
                task['result'] = json.loads(task['result'])
            except Exception:
                pass
        
        return jsonify(task), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# -------------------------
# Email Endpoints
# -------------------------

@app.route('/api/proposal/email', methods=['POST'])
@require_auth(roles=["admin", "sales"])
def proposal_email():
    """Send proposal via email (async)"""
    ok, rl_resp = enforce_rate_limit('POST:/api/proposal/email', 10, 60)
    if not ok:
        return rl_resp
    
    try:
        data = ProposalEmailRequest(**request.get_json())
    except ValidationError as e:
        return jsonify({'error': 'Validation error', 'details': e.errors()}), 400
    
    if not check_resource_access(data.cnpj):
        return jsonify({'error': 'Access denied'}), 403
    
    user = get_current_user()
    
    # Generate PDF first (sync)
    pdf_bytes = generate_proposal_pdf(data.cnpj, data.nome, data.pessoa, [p.model_dump() for p in data.produtos])
    
    # Save temporarily
    base_dir = os.path.dirname(os.path.abspath(__file__))
    save_dir = os.path.join(base_dir, 'generated')
    os.makedirs(save_dir, exist_ok=True)
    ts = time.strftime('%Y%m%d-%H%M%S')
    filename = f"Proposta-{sanitize_filename(data.nome)}-{ts}.pdf"
    filepath = os.path.join(save_dir, filename)
    with open(filepath, 'wb') as f:
        f.write(pdf_bytes)
    
    # Queue email
    email_id = EmailService.queue_email(
        to_email=data.to,
        subject=f"Proposta: {data.nome}",
        body=f"Segue em anexo a proposta '{data.nome}'.\nCliente CNPJ: {data.cnpj}\nResponsável: {data.pessoa}",
        attachment_path=filepath,
        cnpj=data.cnpj
    )
    
    email_sent_count.labels(status='queued').inc()
    audit_log('email_queue', 'proposal', data.nome, {'email_id': email_id, 'to': data.to})
    
    return jsonify({
        'status': 'ok',
        'email_id': email_id,
        'message': 'Email queued for sending'
    }), 202


@app.route('/api/email/queue/stats', methods=['GET'])
@require_auth(roles=["admin"])
def email_queue_stats():
    """Get email queue statistics (admin only)"""
    stats = EmailService.get_queue_stats()
    return jsonify(stats), 200


@app.route('/api/email/queue', methods=['GET'])
@require_auth(roles=["admin"])
def list_email_queue():
    """List email queue (admin only)"""
    try:
        status = request.args.get('status')
        limit = min(100, int(request.args.get('limit', '50')))
        
        with get_db_cursor() as (conn, cur):
            where = f"WHERE status = %s" if status else ""
            params = [status, limit] if status else [limit]
            
            cur.execute(
                f"""
                SELECT id, to_email, subject, status, attempts, max_attempts,
                       last_error, scheduled_at, sent_at, created_at
                FROM email_queue
                {where}
                ORDER BY created_at DESC
                LIMIT %s
                """,
                tuple(params)
            )
            rows = cur.fetchall()
        
        return jsonify(rows), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/email/queue/<int:email_id>/retry', methods=['POST'])
@require_auth(roles=["admin"])
def retry_email(email_id: int):
    """Manually retry failed email"""
    success = EmailService.retry_failed_email(email_id)
    if success:
        audit_log('email_retry', 'email', str(email_id))
        return jsonify({'status': 'ok', 'message': 'Email queued for retry'}), 200
    return jsonify({'error': 'Email not found or not in failed status'}), 404


# -------------------------
# Media Endpoints
# -------------------------

MEDIA_ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'media')
PRODUCTS_MEDIA_DIR = os.path.join(MEDIA_ROOT, 'products')
GENERATED_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'generated')

os.makedirs(PRODUCTS_MEDIA_DIR, exist_ok=True)
os.makedirs(GENERATED_DIR, exist_ok=True)


@app.route('/media/products/<path:filename>', methods=['GET'])
def serve_product_media(filename):
    """Serve product images"""
    return send_from_directory(PRODUCTS_MEDIA_DIR, filename)


@app.route('/media/generated/<path:filename>', methods=['GET'])
@optional_auth()
def serve_generated_pdf(filename):
    """Serve generated PDFs (auth optional for backward compatibility)"""
    return send_from_directory(GENERATED_DIR, filename)


# -------------------------
# Admin Endpoints
# -------------------------

# Admin ban-ip route removed


# Admin unban-ip route removed


# Admin audit-log route removed


# -------------------------
# Utility Routes
# -------------------------

@app.route('/api/_routes', methods=['GET'])
@optional_auth()
def list_routes():
    """List all API routes"""
    routes = []
    for rule in app.url_map.iter_rules():
        routes.append({
            'rule': str(rule),
            'endpoint': rule.endpoint,
            'methods': sorted(list(rule.methods))
        })
    routes.sort(key=lambda r: r['rule'])
    return jsonify(routes), 200


# -------------------------
# Error Handlers
# -------------------------

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500


# -------------------------
# Application Startup
# -------------------------

if __name__ == '__main__':
    try:
        print("🚀 Initializing Qualitec Backend...")
        init_database()
        print("✅ Database initialized")
        
        print("\n📋 Registered routes:")
        for rule in app.url_map.iter_rules():
            methods = ','.join(sorted(list(rule.methods - {'HEAD', 'OPTIONS'})))
            print(f"  {methods:12} {rule}")
        
        print(f"\n🌍 Environment: {settings.ENV}")
        print(f"🔐 JWT enabled: {'✓' if settings.JWT_SECRET_KEY else '✗'}")
        print(f"📧 SMTP configured: {'✓' if settings.SMTP_HOST else '✗'}")
        print(f"🔄 Redis: {settings.REDIS_URL}")
        
        print("\n✅ Server ready!")
        app.run(host='0.0.0.0', port=5000, debug=settings.DEBUG)
    
    except Exception as e:
        print(f"❌ Startup error: {e}")
        raise

