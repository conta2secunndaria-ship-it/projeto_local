# 🚀 Deployment Guide - Qualitec

Guia completo de deployment para produção.

## 📋 Pré-requisitos

- Servidor Linux (Ubuntu 20.04+ recomendado)
- Docker & Docker Compose instalados
- Domínio configurado apontando para o servidor
- Portas abertas: 80, 443, 22

## 🔧 Setup Inicial

### 1. Preparar Servidor

```bash
# Atualizar sistema
sudo apt update && sudo apt upgrade -y

# Instalar Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# Instalar Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Logout e login novamente para aplicar grupo docker
```

### 2. Clonar Repositório

```bash
git clone <repo-url> /opt/qualitec
cd /opt/qualitec
```

### 3. Configurar Variáveis de Ambiente

```bash
# Copiar template
cp env.example .env

# Gerar chave JWT aleatória
JWT_SECRET=$(openssl rand -hex 32)
echo "JWT_SECRET_KEY=$JWT_SECRET" >> .env

# Editar .env
nano .env
```

**Variáveis críticas para alterar:**

```env
# Senhas fortes
DB_PASSWORD=<senha-forte-mysql>
MINIO_ROOT_PASSWORD=<senha-forte-minio>

# JWT (já gerado acima)
JWT_SECRET_KEY=<chave-gerada>

# SMTP (configure com provedor real)
SMTP_HOST=smtp.sendgrid.net
SMTP_USER=apikey
SMTP_PASS=<seu-api-key>

# Domínio
PUBLIC_BASE_URL=https://seu-dominio.com
CORS_ORIGINS=https://seu-dominio.com

# Produção
ENV=production
DEBUG=false
```

### 4. Configurar SSL/HTTPS

```bash
# Criar diretórios
mkdir -p certbot/conf certbot/www

# Primeiro, rodar apenas nginx temporário para certificação
docker-compose -f docker-compose-prod.yml up -d nginx

# Obter certificado Let's Encrypt
docker-compose -f docker-compose-prod.yml run --rm certbot certonly \
  --webroot \
  --webroot-path=/var/www/certbot \
  -d seu-dominio.com \
  --email seu-email@empresa.com \
  --agree-tos \
  --no-eff-email

# Atualizar nginx-prod.conf com seu domínio
sed -i 's/your-domain.com/seu-dominio.com/g' nginx-prod.conf

# Recarregar nginx
docker-compose -f docker-compose-prod.yml restart nginx
```

### 5. Deploy Completo

```bash
# Build e start todos os serviços
docker-compose -f docker-compose-prod.yml up -d

# Verificar logs
docker-compose -f docker-compose-prod.yml logs -f backend

# Verificar health
curl https://seu-dominio.com/health
```

### 6. Inicializar Banco de Dados

```bash
# Criar schema
docker-compose -f docker-compose-prod.yml exec backend python -c "
from backend.database import init_database
init_database()
print('✅ Database initialized')
"

# Criar usuário admin
docker-compose -f docker-compose-prod.yml exec backend python -c "
from backend.auth import hash_password
from backend.database import get_db_cursor
import getpass

password = 'MUDE_ESTA_SENHA_FORTE!'  # ALTERE AQUI
password_hash = hash_password(password)

with get_db_cursor() as (conn, cur):
    cur.execute('''
        INSERT INTO users (cnpj, nome, password_hash, role, is_active)
        VALUES (%s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE 
            password_hash = VALUES(password_hash),
            role = VALUES(role)
    ''', ('00000000000000', 'Admin', password_hash, 'admin', True))
    print('✅ Admin user created')
    print(f'   CNPJ: 00.000.000/0000-00')
    print(f'   Password: {password}')
    print('   ⚠️  CHANGE THIS PASSWORD IMMEDIATELY!')
"
```

## 🔒 Hardening de Segurança

### 1. Firewall

```bash
# UFW (Ubuntu)
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw enable

# Opcional: limitar SSH por IP
sudo ufw limit from 1.2.3.4 to any port 22
```

### 2. Fail2Ban (proteção contra brute force)

```bash
sudo apt install fail2ban -y

# Configurar
sudo cat > /etc/fail2ban/jail.local <<EOF
[sshd]
enabled = true
port = 22
filter = sshd
logpath = /var/log/auth.log
maxretry = 3
bantime = 3600

[nginx-limit-req]
enabled = true
filter = nginx-limit-req
logpath = /var/log/nginx/error.log
maxretry = 5
bantime = 7200
EOF

sudo systemctl restart fail2ban
```

### 3. Atualizar Secrets

```bash
# Rotacionar JWT secret periodicamente
NEW_JWT_SECRET=$(openssl rand -hex 32)
sed -i "s/JWT_SECRET_KEY=.*/JWT_SECRET_KEY=$NEW_JWT_SECRET/" .env

# Restart serviços
docker-compose -f docker-compose-prod.yml restart backend worker
```

### 4. Limitar Acesso a Métricas

```bash
# Editar nginx-prod.conf
# Descomentar linhas de allow/deny em /metrics
# Adicionar IPs permitidos (ex: monitoramento interno)

location /metrics {
    allow 10.0.0.0/8;  # Rede interna
    deny all;
    proxy_pass http://backend:5000/metrics;
}
```

## 📊 Monitoramento

### 1. Configurar Prometheus (Opcional)

```bash
# docker-compose-monitoring.yml
cat > docker-compose-monitoring.yml <<EOF
version: '3.9'
services:
  prometheus:
    image: prom/prometheus:latest
    container_name: prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus_data:/prometheus
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
    restart: always

  grafana:
    image: grafana/grafana:latest
    container_name: grafana
    ports:
      - "3000:3000"
    volumes:
      - grafana_data:/var/lib/grafana
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin123  # MUDE!
    restart: always

volumes:
  prometheus_data:
  grafana_data:
EOF

# prometheus.yml
cat > prometheus.yml <<EOF
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'qualitec-backend'
    static_configs:
      - targets: ['backend:5000']
    metrics_path: '/metrics'
EOF

# Iniciar
docker-compose -f docker-compose-monitoring.yml up -d
```

### 2. Logs Centralizados

```bash
# Configurar logrotate
sudo cat > /etc/logrotate.d/docker <<EOF
/var/lib/docker/containers/*/*.log {
  rotate 7
  daily
  compress
  missingok
  delaycompress
  copytruncate
}
EOF
```

## 💾 Backups Automatizados

### 1. Configurar Cron

```bash
# Editar crontab
sudo crontab -e

# Adicionar linhas:
# Backup diário às 2AM
0 2 * * * cd /opt/qualitec && docker-compose -f docker-compose-prod.yml exec -T backend bash /app/scripts/backup.sh >> /var/log/qualitec-backup.log 2>&1

# Limpar logs antigos
0 3 * * 0 find /var/log/qualitec-*.log -mtime +30 -delete
```

### 2. Backup para S3 (AWS)

```bash
# Instalar AWS CLI
sudo apt install awscli -y

# Configurar
aws configure

# Script de upload
cat > /opt/qualitec/scripts/upload-to-s3.sh <<EOF
#!/bin/bash
BACKUP_DIR=/backups
BUCKET=s3://sua-empresa-backups/qualitec

# Sync backups to S3
aws s3 sync \$BACKUP_DIR \$BUCKET --delete --storage-class STANDARD_IA

echo "✅ Backups uploaded to S3"
EOF

chmod +x /opt/qualitec/scripts/upload-to-s3.sh

# Adicionar ao cron (após backup)
# 30 2 * * * /opt/qualitec/scripts/upload-to-s3.sh
```

## 🔄 Updates & Maintenance

### Atualizar Aplicação

```bash
cd /opt/qualitec

# Backup antes de atualizar
docker-compose -f docker-compose-prod.yml exec backend bash /app/scripts/backup.sh

# Pull latest code
git pull origin main

# Rebuild e restart
docker-compose -f docker-compose-prod.yml build --no-cache
docker-compose -f docker-compose-prod.yml up -d

# Verificar logs
docker-compose -f docker-compose-prod.yml logs -f backend

# Verificar health
curl https://seu-dominio.com/health
```

### Rollback em Caso de Problema

```bash
# Voltar para versão anterior
git log --oneline -n 5  # Ver commits
git checkout <commit-hash>

# Rebuild
docker-compose -f docker-compose-prod.yml up -d --build

# Ou restaurar backup
bash /opt/qualitec/scripts/restore.sh /backups/mysql/qualitec_YYYYMMDD.sql.gz
```

### Migrations

```bash
# Gerar nova migration
docker-compose -f docker-compose-prod.yml exec backend alembic revision --autogenerate -m "description"

# Aplicar migrations
docker-compose -f docker-compose-prod.yml exec backend alembic upgrade head

# Rollback
docker-compose -f docker-compose-prod.yml exec backend alembic downgrade -1
```

## 🚨 Troubleshooting

### 1. Backend não responde

```bash
# Logs
docker-compose -f docker-compose-prod.yml logs --tail=100 backend

# Restart
docker-compose -f docker-compose-prod.yml restart backend

# Verificar MySQL
docker-compose -f docker-compose-prod.yml exec mysql mysql -u root -p -e "SHOW DATABASES;"

# Verificar Redis
docker-compose -f docker-compose-prod.yml exec redis redis-cli ping
```

### 2. Celery tasks travadas

```bash
# Limpar fila
docker-compose -f docker-compose-prod.yml exec redis redis-cli FLUSHDB

# Restart worker
docker-compose -f docker-compose-prod.yml restart worker beat
```

### 3. Disco cheio

```bash
# Verificar uso
df -h
docker system df

# Limpar
docker system prune -a --volumes

# Limpar logs
truncate -s 0 /var/lib/docker/containers/*/*-json.log
```

### 4. SSL expirado

```bash
# Renovar certificado
docker-compose -f docker-compose-prod.yml run --rm certbot renew

# Reload nginx
docker-compose -f docker-compose-prod.yml exec nginx nginx -s reload
```

## 📈 Scaling

### Horizontal Scaling (Multiple Workers)

```bash
# Aumentar workers
docker-compose -f docker-compose-prod.yml up -d --scale worker=4

# Verificar
docker-compose -f docker-compose-prod.yml ps
```

### Database Optimization

```bash
# my.cnf tuning
cat >> /etc/mysql/my.cnf <<EOF
[mysqld]
max_connections = 200
innodb_buffer_pool_size = 2G
innodb_log_file_size = 512M
query_cache_size = 64M
EOF

# Restart
docker-compose -f docker-compose-prod.yml restart mysql
```

## ✅ Checklist Final

- [ ] SSL/HTTPS configurado e funcionando
- [ ] Todas as senhas alteradas para valores fortes
- [ ] JWT_SECRET_KEY único e aleatório
- [ ] Firewall configurado
- [ ] Backups automatizados e testados
- [ ] Monitoramento ativo (health checks)
- [ ] Logs sendo coletados
- [ ] SMTP configurado e testado
- [ ] CORS configurado com domínios corretos
- [ ] Rate limiting ativo
- [ ] Certbot renewal automático configurado
- [ ] Documentação atualizada
- [ ] Contatos de emergência definidos

## 📞 Suporte

Em caso de problemas críticos:
- Email: vendas@qualitecinstrumentos.com.br
- Telefone: (11) 3902-3032

---

**Última atualização:** 2024-01-06

