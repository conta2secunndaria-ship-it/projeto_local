# ⚡ Quick Start Guide

## 🚀 Start em 5 Minutos

### 1. Clone e Configure

```bash
git clone <repo-url> qualitec
cd qualitec

# Criar .env
cp env.example .env

# Gerar chave JWT
echo "JWT_SECRET_KEY=$(openssl rand -hex 32)" >> .env
```

### 2. Start com Docker

```bash
# Build e start todos os serviços
docker-compose up -d

# Ver logs
docker-compose logs -f backend
```

### 3. Criar Admin

```bash
docker-compose exec backend python -c "
from backend.auth import hash_password
from backend.database import get_db_cursor

password_hash = hash_password('admin123')

with get_db_cursor() as (conn, cur):
    cur.execute('''
        INSERT INTO users (cnpj, nome, password_hash, role)
        VALUES (%s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE password_hash = VALUES(password_hash)
    ''', ('00000000000000', 'Admin', password_hash, 'admin'))
    print('✅ Admin created: CNPJ=00.000.000/0000-00, Password=admin123')
"
```

### 4. Testar

```bash
# Health check
curl http://localhost:5000/health

# Login
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "cnpj": "00000000000000",
    "nome": "Admin",
    "password": "admin123"
  }'

# Acesse o frontend
open http://localhost:8080
```

## 📝 Comandos Úteis

### Docker

```bash
# Start
docker-compose up -d

# Stop
docker-compose down

# Logs
docker-compose logs -f [service]

# Restart
docker-compose restart [service]

# Rebuild
docker-compose build --no-cache
docker-compose up -d

# Clean
docker-compose down -v  # Remove volumes!
```

### Database

```bash
# MySQL shell
docker-compose exec mysql mysql -u root -p qualitec

# Backup
docker-compose exec backend bash /app/scripts/backup.sh

# Restore
docker-compose exec backend bash /app/scripts/restore.sh /backups/mysql/file.sql.gz

# Check tables
docker-compose exec mysql mysql -u root -p -e "USE qualitec; SHOW TABLES;"
```

### Celery

```bash
# Ver tasks ativas
docker-compose exec worker celery -A backend.celery_app.celery inspect active

# Limpar fila
docker-compose exec redis redis-cli FLUSHDB

# Stats
docker-compose exec worker celery -A backend.celery_app.celery inspect stats
```

### Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f worker
docker-compose logs -f nginx

# Last 100 lines
docker-compose logs --tail=100 backend
```

## 🧪 Testing

```bash
# Install dev dependencies
pip install -r requirements.txt

# Run tests
pytest tests/ -v

# With coverage
pytest tests/ --cov=backend --cov-report=html

# Open coverage report
open htmlcov/index.html
```

## 🔧 Development

```bash
# Run backend locally (sem Docker)
export $(cat .env | xargs)
cd backend
python app.py

# Run tests
pytest tests/ -v

# Lint
flake8 backend/
black backend/
isort backend/

# Type check
mypy backend/ --ignore-missing-imports
```

## 📊 Monitoring

```bash
# Health check
curl http://localhost:5000/health | jq

# Metrics
curl http://localhost:5000/metrics

# Email queue stats (precisa auth)
curl -H "Authorization: Bearer <token>" \
  http://localhost:5000/api/email/queue/stats | jq

# Flower UI (se configurado)
open http://localhost:5555
```

## 🐛 Troubleshooting

### Backend não inicia

```bash
# Check logs
docker-compose logs backend

# Verificar MySQL
docker-compose exec mysql mysqladmin ping -h localhost -u root -p

# Recreate
docker-compose up -d --force-recreate backend
```

### Tasks não processam

```bash
# Check worker logs
docker-compose logs worker

# Restart worker
docker-compose restart worker

# Check Redis
docker-compose exec redis redis-cli ping
```

### Emails não enviam

```bash
# Check queue
docker-compose exec backend python -c "
from backend.email_service import EmailService
stats = EmailService.get_queue_stats()
print(stats)
"

# Process manually
docker-compose exec backend python -c "
from backend.email_service import EmailService
processed = EmailService.process_queue()
print(f'Processed: {processed}')
"
```

## 📚 Endpoints Rápidos

### Auth

```bash
# Register
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "cnpj": "09117117000124",
    "nome": "João Silva",
    "password": "senha123",
    "role": "sales"
  }'

# Login
TOKEN=$(curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "cnpj": "09117117000124",
    "nome": "João Silva",
    "password": "senha123"
  }' | jq -r '.access_token')

echo "Token: $TOKEN"
```

### Proposals

```bash
# Generate PDF (async)
curl -X POST http://localhost:5000/api/proposal/pdf \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "cnpj": "09117117000124",
    "nome": "Proposta Teste",
    "pessoa": "João Silva",
    "produtos": [
      {"nome": "Produto 1"},
      {"nome": "Produto 2"}
    ]
  }'

# Send email
curl -X POST http://localhost:5000/api/proposal/email \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "cnpj": "09117117000124",
    "nome": "Proposta Teste",
    "pessoa": "João Silva",
    "produtos": [{"nome": "Produto 1"}],
    "to": "cliente@empresa.com"
  }'
```

### Admin

```bash
# List users
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:5000/api/users | jq

# Audit log
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:5000/api/admin/audit-log?limit=10 | jq

# Email queue
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:5000/api/email/queue | jq
```

## 🔑 Default Credentials

**Development:**
- CNPJ: `00.000.000/0000-00`
- Nome: `Admin`
- Password: `admin123`
- Role: `admin`

**⚠️ MUDE EM PRODUÇÃO!**

## 🌐 URLs

| Service | URL | Notes |
|---------|-----|-------|
| Frontend | http://localhost:8080 | Web UI |
| Backend API | http://localhost:5000 | REST API |
| Health | http://localhost:5000/health | Status |
| Metrics | http://localhost:5000/metrics | Prometheus |
| MinIO Console | http://localhost:9001 | Object storage |
| Flower | http://localhost:5555 | Celery monitor (opcional) |

## 📦 Project Structure

```
projeto-5.1/
├── backend/
│   ├── app.py              # Main Flask app
│   ├── auth.py             # JWT authentication
│   ├── config.py           # Configuration
│   ├── database.py         # DB utilities
│   ├── email_service.py    # Email queue
│   ├── models.py           # Pydantic models
│   ├── monitoring.py       # Metrics & health
│   ├── celery_app.py       # Celery config
│   ├── tasks.py            # Celery tasks
│   └── generated/          # Generated PDFs
├── Frontend/
│   ├── index.html
│   ├── app.js
│   └── style.css
├── tests/
│   ├── conftest.py
│   ├── test_auth.py
│   ├── test_api.py
│   └── test_models.py
├── scripts/
│   ├── backup.sh
│   └── restore.sh
├── migrations/
│   └── versions/
├── docker-compose.yml      # Development
├── docker-compose-prod.yml # Production
├── Dockerfile
├── nginx.conf              # Development
├── nginx-prod.conf         # Production
├── requirements.txt
├── env.example
├── README.md
├── DEPLOYMENT.md
├── QUICKSTART.md
└── TECHNICAL_OVERVIEW.md
```

## 🎯 Next Steps

1. **Configure SMTP** - Edit `.env` with real email credentials
2. **Change Secrets** - Generate new JWT_SECRET_KEY and passwords
3. **Setup Backups** - Configure cron for automatic backups
4. **Enable HTTPS** - Use nginx-prod.conf with SSL certificates
5. **Setup Monitoring** - Configure Prometheus + Grafana
6. **Review Security** - Follow DEPLOYMENT.md checklist

## 📞 Need Help?

- **Documentation:** See README.md, DEPLOYMENT.md, TECHNICAL_OVERVIEW.md
- **Issues:** Check GitHub Issues
- **Support:** vendas@qualitecinstrumentos.com.br
- **Phone:** (11) 3902-3032

---

**Happy coding! 🚀**

