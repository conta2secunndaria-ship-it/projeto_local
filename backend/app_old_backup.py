import os
import re
import json
import time
from io import BytesIO
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from email.mime.text import MIMEText
from flask import Flask, request, jsonify, Response, send_from_directory
from flask_cors import CORS
import mysql.connector
from mysql.connector import errorcode
from dotenv import load_dotenv
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white, black
from werkzeug.utils import secure_filename
import hashlib
try:
    from PIL import Image
except Exception:
    Image = None

load_dotenv()
DB_CONFIG = {
    'host': os.environ.get('MYSQL_HOST') or os.environ.get('DB_HOST', '127.0.0.1'),
    'user': os.environ.get('MYSQL_USER') or os.environ.get('DB_USER', 'root'),
    'password': os.environ.get('MYSQL_PASSWORD') or os.environ.get('DB_PASSWORD', 'nova_senha'),
    'database': os.environ.get('MYSQL_DATABASE') or os.environ.get('DB_NAME', 'qualitec'),
    'port': int(os.environ.get('MYSQL_PORT') or os.environ.get('DB_PORT', '3306')),
}
app = Flask(__name__)
# Restrict CORS to local frontend origins (127.0.0.1, localhost e IP local)
try:
    local_ip = os.environ.get('LOCAL_IP') or '192.168.0.193'
except Exception:
    local_ip = '192.168.0.193'
CORS(app, resources={r"/*": {"origins": [
    "http://127.0.0.1:8000",
    "http://localhost:8000",
    f"http://{local_ip}:8000"
]}})


@app.after_request
def add_security_headers(resp):
    # Basic security headers for API responses
    resp.headers['X-Content-Type-Options'] = 'nosniff'
    resp.headers['X-Frame-Options'] = 'DENY'
    resp.headers['Referrer-Policy'] = 'no-referrer'
    return resp


# Simple in-memory rate limiting (per IP and route key)
RATE_LIMIT_STATE = {}

def get_client_ip():
    fwd = request.headers.get('X-Forwarded-For')
    if fwd:
        return fwd.split(',')[0].strip()
    return request.remote_addr or 'unknown'

def enforce_rate_limit(bucket: str, max_requests: int = 120, window_seconds: int = 60):
    ip = get_client_ip()
    now = time.time()
    key = f"{ip}:{bucket}"
    timestamps = RATE_LIMIT_STATE.get(key, [])
    # prune timestamps outside window
    timestamps = [t for t in timestamps if now - t < window_seconds]
    if len(timestamps) >= max_requests:
        resp = jsonify({'error': 'Too Many Requests'})
        resp.status_code = 429
        resp.headers['Retry-After'] = str(int(window_seconds))
        RATE_LIMIT_STATE[key] = timestamps
        return False, resp
    timestamps.append(now)
    RATE_LIMIT_STATE[key] = timestamps
    return True, None


def get_connection(db_required=True):
    config = DB_CONFIG.copy()
    if not db_required:
        config.pop('database', None)
    return mysql.connector.connect(**config)


def init_db():
    try:
        conn = get_connection(db_required=True)
    except mysql.connector.Error as err:
        if err.errno == errorcode.ER_BAD_DB_ERROR:
            # Create database if it doesn't exist
            server_conn = get_connection(db_required=False)
            server_cur = server_conn.cursor()
            server_cur.execute(f"CREATE DATABASE IF NOT EXISTS `{DB_CONFIG['database']}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
            server_conn.commit()
            server_cur.close()
            server_conn.close()
            conn = get_connection(db_required=True)
        else:
            raise

    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            cnpj CHAR(14) NOT NULL,
            nome VARCHAR(255) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE KEY uniq_cnpj (cnpj),
            INDEX idx_created_at (created_at),
            INDEX idx_cnpj (cnpj)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id BIGINT AUTO_INCREMENT PRIMARY KEY,
            cnpj CHAR(14) NOT NULL,
            pessoa VARCHAR(255) NOT NULL,
            nome VARCHAR(255) NOT NULL,
            acao ENUM('download','email') NOT NULL,
            produtos JSON NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            INDEX idx_hist_cnpj (cnpj),
            INDEX idx_hist_created_at (created_at)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS product_images (
            id BIGINT AUTO_INCREMENT PRIMARY KEY,
            filename VARCHAR(255) NOT NULL,
            url VARCHAR(1024) NOT NULL,
            mime VARCHAR(100) NOT NULL,
            size_bytes INT NOT NULL,
            width INT NULL,
            height INT NULL,
            sha256 CHAR(64) NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE KEY uniq_filename (filename),
            INDEX idx_created_at (created_at)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
    """)
    conn.commit()
    cur.close()
    conn.close()


@app.route('/api/users', methods=['POST'])
def create_or_update_user():
    ok, rl_resp = enforce_rate_limit('POST:/api/users', 60, 60)
    if not ok:
        return rl_resp
    # Parse JSON de forma resiliente
    data = request.get_json(silent=True)
    if data is None:
        try:
            raw = request.get_data(cache=False) or b"{}"
            data = json.loads(raw.decode('utf-8', errors='ignore'))
        except Exception:
            return jsonify({'error': 'JSON inválido no corpo da requisição'}), 400
    cnpj = data.get('cnpj')
    nome = (data.get('nome') or '').strip()
    if not cnpj or not nome:
        return jsonify({'error': 'cnpj e nome são obrigatórios'}), 400

    # sanitize CNPJ to digits-only and basic validation
    cnpj_digits = re.sub(r'\D', '', cnpj)
    if len(cnpj_digits) != 14:
        return jsonify({'error': 'CNPJ inválido'}), 400

    if len(nome) > 255:
        return jsonify({'error': 'nome muito longo'}), 400

    try:
        conn = get_connection()
        cur = conn.cursor()
        # upsert by cnpj
        cur.execute(
            """
            INSERT INTO users (cnpj, nome)
            VALUES (%s, %s)
            ON DUPLICATE KEY UPDATE nome = VALUES(nome)
            """,
            (cnpj_digits, nome)
        )
        conn.commit()
        cur.close()
        conn.close()
        return jsonify({'status': 'ok'}), 200
    except mysql.connector.Error as err:
        return jsonify({'error': str(err)}), 500


@app.route('/api/users', methods=['GET'])
def list_users():
    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cnpj = request.args.get('cnpj')
        if cnpj:
            cnpj_digits = re.sub(r'\D', '', cnpj)
            cur.execute("SELECT id, cnpj, nome, created_at FROM users WHERE cnpj = %s ORDER BY created_at DESC", (cnpj_digits,))
        else:
            cur.execute("SELECT id, cnpj, nome, created_at FROM users ORDER BY created_at DESC")
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return jsonify(rows), 200
    except mysql.connector.Error as err:
        return jsonify({'error': str(err)}), 500


@app.route('/api/history', methods=['POST'])
def create_history_item():
    ok, rl_resp = enforce_rate_limit('POST:/api/history', 30, 60)
    if not ok:
        return rl_resp
    # Tentar parsear JSON de forma resiliente, evitando 400 genérico do Flask
    data = request.get_json(silent=True)
    if data is None:
        try:
            raw = request.get_data(cache=False) or b"{}"
            data = json.loads(raw.decode('utf-8', errors='ignore'))
        except Exception:
            return jsonify({'error': 'JSON inválido no corpo da requisição'}), 400
    cnpj = data.get('cnpj')
    nome = (data.get('nome') or '').strip()  # proposal name
    pessoa = (data.get('pessoa') or '').strip()  # user name
    acao = data.get('acao')  # 'download' or 'email'
    produtos = data.get('produtos')

    if not cnpj or not nome or not pessoa or not acao or produtos is None:
        return jsonify({'error': 'Campos obrigatórios: cnpj, nome, pessoa, acao, produtos'}), 400

    cnpj_digits = re.sub(r'\D', '', cnpj)
    if len(cnpj_digits) != 14:
        return jsonify({'error': 'CNPJ inválido'}), 400

    if acao not in ('download', 'email'):
        return jsonify({'error': 'acao inválida'}), 400

    if len(nome) > 255 or len(pessoa) > 255:
        return jsonify({'error': 'nome ou pessoa muito longo'}), 400

    # aceitar string JSON ou lista
    if isinstance(produtos, str):
        try:
            produtos = json.loads(produtos)
        except Exception:
            return jsonify({'error': 'produtos inválido; deve ser lista JSON'}), 400
    if not isinstance(produtos, list):
        return jsonify({'error': 'produtos deve ser uma lista'}), 400

    if len(produtos) > 100:
        return jsonify({'error': 'muitos produtos'}), 400

    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO history (cnpj, pessoa, nome, acao, produtos)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (cnpj_digits, pessoa, nome, acao, json.dumps(produtos))
        )
        conn.commit()
        cur.close()
        conn.close()
        return jsonify({'status': 'ok'}), 200
    except mysql.connector.Error as err:
        return jsonify({'error': str(err)}), 500


@app.route('/api/history', methods=['GET'])
def list_history():
    ok, rl_resp = enforce_rate_limit('GET:/api/history', 120, 60)
    if not ok:
        return rl_resp
    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        # Query params
        cnpj = request.args.get('cnpj')
        acao = request.args.get('acao')
        q = (request.args.get('q') or '').strip()
        date_from = request.args.get('from')
        date_to = request.args.get('to')
        # Pagination params
        try:
            limit = max(1, min(100, int(request.args.get('limit', '20'))))
        except ValueError:
            limit = 20
        try:
            offset = max(0, int(request.args.get('offset', '0')))
        except ValueError:
            offset = 0

        where_parts = []
        params = []
        if cnpj:
            cnpj_digits = re.sub(r'\D', '', cnpj)
            where_parts.append("cnpj = %s")
            params.append(cnpj_digits)
        if acao in ('download', 'email'):
            where_parts.append("acao = %s")
            params.append(acao)
        # Date filtering (YYYY-MM-DD)
        date_re = re.compile(r'^\d{4}-\d{2}-\d{2}$')
        if date_from and date_re.match(date_from):
            where_parts.append("created_at >= %s")
            params.append(f"{date_from} 00:00:00")
        if date_to and date_re.match(date_to):
            where_parts.append("created_at <= %s")
            params.append(f"{date_to} 23:59:59")
        if q:
            like = f"%{q.lower()}%"
            where_parts.append("(LOWER(nome) LIKE %s OR LOWER(pessoa) LIKE %s)")
            params.extend([like, like])

        where_clause = f" WHERE {' AND '.join(where_parts)}" if where_parts else ""

        # Total count
        cur.execute(f"SELECT COUNT(*) AS total FROM history{where_clause}", tuple(params))
        total_row = cur.fetchone()
        total = int(total_row['total']) if total_row and 'total' in total_row else 0

        # Paged items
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
        cur.close()
        conn.close()

        # parse produtos JSON if needed
        for r in rows:
            if isinstance(r.get('produtos'), str):
                try:
                    r['produtos'] = json.loads(r['produtos'])
                except Exception:
                    r['produtos'] = []

        meta = {
            'items': rows,
            'count': len(rows),
            'total': total,
            'limit': limit,
            'offset': offset,
            'nextOffset': (offset + limit) if (offset + limit) < total else None,
            'prevOffset': (offset - limit) if offset > 0 else None,
        }
        return jsonify(meta), 200
    except mysql.connector.Error as err:
        return jsonify({'error': str(err)}), 500


@app.route('/api/history/<int:item_id>', methods=['GET'])
def get_history_item(item_id: int):
    ok, rl_resp = enforce_rate_limit('GET:/api/history/:id', 120, 60)
    if not ok:
        return rl_resp
    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT id, cnpj, pessoa, nome, acao, produtos, created_at
            FROM history
            WHERE id = %s
            """,
            (item_id,)
        )
        row = cur.fetchone()
        cur.close()
        conn.close()
        if not row:
            return jsonify({'error': 'Item não encontrado'}), 404
        # parse produtos JSON
        if isinstance(row.get('produtos'), str):
            try:
                row['produtos'] = json.loads(row['produtos'])
            except Exception:
                row['produtos'] = []
        return jsonify(row), 200
    except mysql.connector.Error as err:
        return jsonify({'error': str(err)}), 500


@app.route('/api/_routes', methods=['GET'])
def list_routes():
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
# Static media serving
# -------------------------
MEDIA_ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'media')
PRODUCTS_MEDIA_DIR = os.path.join(MEDIA_ROOT, 'products')
os.makedirs(PRODUCTS_MEDIA_DIR, exist_ok=True)

@app.route('/media/products/<path:filename>', methods=['GET'])
def serve_product_media(filename):
    # Security: werkzeug's send_from_directory handles path traversal protections
    return send_from_directory(PRODUCTS_MEDIA_DIR, filename)


# -------------------------
# Media upload endpoint
# -------------------------
ALLOWED_IMAGE_MIMES = {'image/jpeg', 'image/png', 'image/webp'}
MAX_IMAGE_BYTES = int(os.environ.get('MAX_IMAGE_BYTES', str(5 * 1024 * 1024)))  # 5MB default

def _guess_extension(mime: str) -> str:
    if mime == 'image/jpeg':
        return '.jpg'
    if mime == 'image/png':
        return '.png'
    if mime == 'image/webp':
        return '.webp'
    return ''

@app.route('/api/media/upload', methods=['POST'])
def upload_media():
    ok, rl_resp = enforce_rate_limit('POST:/api/media/upload', 20, 60)
    if not ok:
        return rl_resp

    if 'image' not in request.files:
        return jsonify({'error': 'Campo image (multipart/form-data) é obrigatório'}), 400
    file = request.files['image']
    if not file or file.filename == '':
        return jsonify({'error': 'Arquivo não enviado'}), 400

    mime = file.mimetype or ''
    if mime not in ALLOWED_IMAGE_MIMES:
        return jsonify({'error': 'Formato inválido. Use JPEG, PNG ou WEBP'}), 400

    # Read content with size cap
    file.stream.seek(0, os.SEEK_END)
    size = file.stream.tell()
    file.stream.seek(0)
    if size > MAX_IMAGE_BYTES:
        return jsonify({'error': f'Arquivo excede o limite de {MAX_IMAGE_BYTES} bytes'}), 400

    # Compute sha256 and optionally validate image
    data = file.read()
    sha256 = hashlib.sha256(data).hexdigest()
    width = None
    height = None
    try:
        if Image is not None:
            img = Image.open(BytesIO(data))
            img.verify()  # verifies integrity
            # reopen to get size
            img2 = Image.open(BytesIO(data))
            width, height = img2.size
    except Exception:
        return jsonify({'error': 'Imagem corrompida ou inválida'}), 400

    # Filename
    base_name = secure_filename(os.path.splitext(file.filename)[0]) or 'image'
    ext = _guess_extension(mime) or os.path.splitext(file.filename)[1].lower() or '.bin'
    ts = time.strftime('%Y%m%d-%H%M%S')
    final_name = f"{base_name}-{ts}-{sha256[:8]}{ext}"
    save_path = os.path.join(PRODUCTS_MEDIA_DIR, final_name)

    # Save to disk
    with open(save_path, 'wb') as f:
        f.write(data)

    # Build URL (relative and absolute)
    relative_url = f"/media/products/{final_name}"
    origin = request.headers.get('Origin') or ''
    # Prefer server external URL via env, fallback to local
    public_base = os.environ.get('PUBLIC_BASE_URL') or f"http://{request.host}"
    absolute_url = f"{public_base}{relative_url}"

    # Persist metadata
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO product_images (filename, url, mime, size_bytes, width, height, sha256)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (final_name, absolute_url, mime, int(size), width, height, sha256)
        )
        conn.commit()
        cur.close()
        conn.close()
    except mysql.connector.Error as err:
        # On DB error, still return success with file stored; include warning
        return jsonify({
            'url': absolute_url,
            'filename': final_name,
            'mime': mime,
            'size': size,
            'width': width,
            'height': height,
            'sha256': sha256,
            'warning': f'db_error: {str(err)}'
        }), 201

    return jsonify({
        'url': absolute_url,
        'filename': final_name,
        'mime': mime,
        'size': size,
        'width': width,
        'height': height,
        'sha256': sha256
    }), 201


# -------------------------
# PDF Generation Utilities
# -------------------------
def sanitize_filename(name: str) -> str:
    safe = re.sub(r'[^A-Za-z0-9._-]+', '_', str(name or ''))
    safe = safe.strip('_')
    return safe or 'proposta'

def generate_proposal_pdf(cnpj: str, nome: str, pessoa: str, produtos: list) -> bytes:
    """Gera PDF padronizado com cabeçalho da marca e lista de itens."""
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    width, height = A4

    # Paleta da marca (azul Qualitec)
    brand_blue = HexColor('#1E4B8E')

    # Helpers para cabeçalho e nova página
    def draw_header():
        # Barra superior com a marca
        c.setFillColor(brand_blue)
        c.rect(0, height - 70, width, 70, stroke=0, fill=1)
        c.setFillColor(white)
        c.setFont("Helvetica-Bold", 16)
        c.drawString(40, height - 45, "QUALITEC - INSTRUMENTOS DE MEDIÇÃO")
        c.setFont("Helvetica", 9)
        c.drawString(40, height - 60, "vendas@qualitecinstrumentos.com.br • (11) 3902-3032")

    def start_page():
        draw_header()

    # Inicia primeira página
    start_page()
    y = height - 90  # abaixo do cabeçalho

    # Bloco de identificação da proposta
    c.setFillColor(black)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(40, y, "Proposta de Produtos")
    y -= 22
    c.setFont("Helvetica", 11)
    c.drawString(40, y, f"Cliente: {nome}")
    y -= 16
    c.drawString(40, y, f"CNPJ: {cnpj}")
    y -= 16
    c.drawString(40, y, f"Responsável: {pessoa}")
    y -= 24

    # Lista de itens
    c.setFont("Helvetica-Bold", 12)
    c.drawString(40, y, "Itens da Proposta:")
    y -= 16
    c.setFont("Helvetica", 11)
    for idx, p in enumerate(produtos or [], 1):
        try:
            nome_item = p.get('nome') if isinstance(p, dict) else str(p)
        except Exception:
            nome_item = str(p)
        nome_item = (nome_item or '').strip()
        c.drawString(50, y, f"{idx}. {nome_item}")
        y -= 16
        # Quebra de página com re-render do cabeçalho
        if y < 80:
            c.showPage()
            start_page()
            y = height - 90
            c.setFont("Helvetica", 11)

    # Finaliza
    c.save()
    pdf_bytes = buf.getvalue()
    buf.close()
    return pdf_bytes

# -------------------------
# Proposal PDF Endpoint
# -------------------------
@app.route('/api/proposal/pdf', methods=['POST'])
def proposal_pdf():
    ok, rl_resp = enforce_rate_limit('POST:/api/proposal/pdf', 60, 60)
    if not ok:
        return rl_resp

    try:
        data = request.get_json(silent=True) or {}
        if not data:
            raw = request.get_data(cache=False) or b"{}"
            data = json.loads(raw.decode('utf-8', errors='ignore'))
    except Exception:
        return jsonify({'error': 'JSON inválido: corpo não pôde ser analisado'}), 400

    cnpj = data.get('cnpj')
    nome = data.get('nome')
    pessoa = data.get('pessoa')
    produtos = data.get('produtos')

    # aceitar string JSON ou lista
    if isinstance(produtos, str):
        try:
            produtos = json.loads(produtos)
        except Exception:
            return jsonify({'error': 'produtos inválido; deve ser lista JSON'}), 400

    if not cnpj or not nome or not pessoa or not isinstance(produtos, list):
        return jsonify({'error': 'Campos obrigatórios ausentes ou inválidos'}), 400

    cnpj_digits = re.sub(r'\D', '', str(cnpj))
    if not re.match(r'^\d{14}$', cnpj_digits):
        return jsonify({'error': 'CNPJ inválido'}), 400

    pdf_bytes = generate_proposal_pdf(cnpj_digits, nome, pessoa, produtos)
    filename = f"Proposta-{sanitize_filename(nome)}.pdf"

    # Salvar cópia no disco
    try:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        save_dir = os.path.join(base_dir, 'generated')
        os.makedirs(save_dir, exist_ok=True)
        ts = time.strftime('%Y%m%d-%H%M%S')
        save_name = f"Proposta-{sanitize_filename(nome)}-{ts}.pdf"
        save_path = os.path.join(save_dir, save_name)
        with open(save_path, 'wb') as f:
            f.write(pdf_bytes)
    except Exception as e:
        # Não bloquear resposta ao cliente se falhar ao salvar
        print('Falha ao salvar PDF no disco:', e)
    resp = Response(pdf_bytes, mimetype='application/pdf')
    resp.headers['Content-Disposition'] = f'attachment; filename="{filename}"'
    return resp

# -------------------------
# Proposal Email Endpoint
# -------------------------
@app.route('/api/proposal/email', methods=['POST'])
def proposal_email():
    ok, rl_resp = enforce_rate_limit('POST:/api/proposal/email', 30, 60)
    if not ok:
        return rl_resp

    try:
        data = request.get_json(silent=True) or {}
        if not data:
            raw = request.get_data(cache=False) or b"{}"
            data = json.loads(raw.decode('utf-8', errors='ignore'))
    except Exception:
        return jsonify({'error': 'JSON inválido: corpo não pôde ser analisado'}), 400

    cnpj = data.get('cnpj')
    nome = data.get('nome')
    pessoa = data.get('pessoa')
    produtos = data.get('produtos')
    to_email = (data.get('to') or '').strip()

    # aceitar string JSON ou lista
    if isinstance(produtos, str):
        try:
            produtos = json.loads(produtos)
        except Exception:
            return jsonify({'error': 'produtos inválido; deve ser lista JSON'}), 400

    if not cnpj or not nome or not pessoa or not isinstance(produtos, list):
        return jsonify({'error': 'Campos obrigatórios ausentes ou inválidos'}), 400

    cnpj_digits = re.sub(r'\D', '', str(cnpj))
    if not re.match(r'^\d{14}$', cnpj_digits):
        return jsonify({'error': 'CNPJ inválido'}), 400

    # Generate PDF attachment
    pdf_bytes = generate_proposal_pdf(cnpj_digits, nome, pessoa, produtos)
    filename = f"Proposta-{sanitize_filename(nome)}.pdf"

    # Salvar cópia no disco
    try:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        save_dir = os.path.join(base_dir, 'generated')
        os.makedirs(save_dir, exist_ok=True)
        ts = time.strftime('%Y%m%d-%H%M%S')
        save_name = f"Proposta-{sanitize_filename(nome)}-{ts}.pdf"
        save_path = os.path.join(save_dir, save_name)
        with open(save_path, 'wb') as f:
            f.write(pdf_bytes)
    except Exception as e:
        print('Falha ao salvar PDF de e-mail no disco:', e)

    # SMTP configuration from env
    smtp_host = os.environ.get('SMTP_HOST')
    smtp_port = int(os.environ.get('SMTP_PORT', '587'))
    smtp_user = os.environ.get('SMTP_USER')
    smtp_pass = os.environ.get('SMTP_PASS')
    smtp_tls = (os.environ.get('SMTP_TLS', 'true').lower() == 'true')
    email_from = os.environ.get('EMAIL_FROM') or (smtp_user or 'no-reply@qualitec.local')
    default_to = os.environ.get('EMAIL_TO') or 'samuel.tarif@gmail.com'
    email_to = to_email or default_to

    if not smtp_host:
        # Simulate sending if SMTP is not configured
        return jsonify({'status': 'ok', 'simulated': True, 'to': email_to}), 200

    try:
        msg = MIMEMultipart()
        msg['From'] = email_from
        msg['To'] = email_to
        msg['Subject'] = f"Proposta: {nome}"
        body = f"Segue em anexo a proposta '{nome}'.\nCliente CNPJ: {cnpj_digits}\nResponsável: {pessoa}"
        msg.attach(MIMEText(body, 'plain'))

        pdf_part = MIMEApplication(pdf_bytes, _subtype='pdf')
        pdf_part.add_header('Content-Disposition', 'attachment', filename=filename)
        msg.attach(pdf_part)

        server = smtplib.SMTP(smtp_host, smtp_port, timeout=15)
        if smtp_tls:
            server.starttls()
        if smtp_user and smtp_pass:
            server.login(smtp_user, smtp_pass)
        server.sendmail(email_from, [email_to], msg.as_string())
        server.quit()
        return jsonify({'status': 'ok', 'to': email_to}), 200
    except Exception as e:
        return jsonify({'error': f'Falha ao enviar email: {str(e)}'}), 500


if __name__ == '__main__':
    try:
        init_db()
    except Exception as e:
        print('DB init error:', e)
    # Debug: listar rotas registradas
    try:
        print('Registered routes:')
        for rule in app.url_map.iter_rules():
            print(f" - {rule} -> {rule.endpoint} [{','.join(sorted(list(rule.methods)))}]")
    except Exception as e:
        print('Failed to list routes:', e)
    app.run(host='0.0.0.0', port=5000)