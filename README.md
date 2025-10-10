# Sistema Qualitec - Geração de Propostas

Sistema completo para geração de propostas em PDF e envio por email, desenvolvido com Flask (backend) e JavaScript (frontend).

## 🚀 Funcionalidades

- **Geração de PDFs**: Criação automática de propostas em PDF
- **Envio por Email**: Integração com SendGrid para envio de emails
- **Sistema de Usuários**: Autenticação e controle de acesso
- **Histórico**: Rastreamento de todas as propostas geradas
- **Interface Moderna**: Frontend responsivo e intuitivo
- **Docker**: Deploy completo com Docker Compose

## 🏗️ Arquitetura

### Backend (Flask)
- **API REST**: Endpoints para todas as funcionalidades
- **Autenticação JWT**: Sistema seguro de login
- **Banco de Dados**: MySQL com migrações Alembic
- **Fila de Emails**: Sistema assíncrono com Celery + Redis
- **Monitoramento**: Health checks e métricas

### Frontend (JavaScript)
- **Interface Responsiva**: Design moderno e mobile-friendly
- **Componentes Modulares**: Código organizado e reutilizável
- **Validação**: Validação client-side e server-side
- **Histórico**: Visualização de propostas anteriores

### Infraestrutura
- **Docker**: Containerização completa
- **Nginx**: Proxy reverso e servidor web
- **MySQL**: Banco de dados principal
- **Redis**: Cache e filas
- **MinIO**: Armazenamento de arquivos

## 🛠️ Tecnologias

### Backend
- Python 3.11
- Flask
- MySQL
- Redis
- Celery
- SendGrid
- ReportLab (PDF)

### Frontend
- HTML5/CSS3
- JavaScript ES6+
- Fetch API
- Local Storage

### DevOps
- Docker
- Docker Compose
- Nginx
- Alembic (migrations)

## 📦 Instalação

### Pré-requisitos
- Docker
- Docker Compose

### Configuração

1. **Clone o repositório**
```bash
git clone <repository-url>
cd projeto-5.1
```

2. **Configure as variáveis de ambiente**
```bash
cp env.example .env
# Edite o arquivo .env com suas configurações
```

3. **Inicie os serviços**
```bash
docker-compose up -d
```

4. **Acesse o sistema**
- Frontend: http://localhost:8080
- Backend API: http://localhost:5000
- MinIO: http://localhost:9000

## 🔧 Configuração

### Variáveis de Ambiente (.env)

```env
# Database
DB_HOST=mysql
DB_PORT=3306
DB_USER=root
DB_PASSWORD=nova_senha
DB_NAME=qualitec

# SendGrid
SENDGRID_API_KEY=sua_chave_sendgrid
EMAIL_FROM=seu_email@dominio.com
EMAIL_TO=destinatario@dominio.com

# JWT
JWT_SECRET_KEY=sua_chave_secreta_jwt

# Redis
REDIS_URL=redis://redis:6379/0
```

### SendGrid Setup

1. Crie uma conta no SendGrid
2. Gere uma API Key
3. Configure o email remetente
4. Adicione a chave no arquivo .env

## 📱 Uso

### Login
- O sistema permite login com CNPJ + Nome
- Usuários são criados automaticamente no primeiro acesso

### Gerar Proposta
1. Selecione os produtos desejados
2. Clique em "Gerar PDF"
3. O arquivo será baixado automaticamente

### Enviar por Email
1. Gere a proposta
2. Clique em "Enviar por Email"
3. Digite o email de destino
4. O sistema enviará automaticamente

### Histórico
- Visualize todas as propostas geradas
- Filtre por CNPJ ou data
- Rebaixe arquivos anteriores

## 🐳 Docker

### Comandos Úteis

```bash
# Iniciar todos os serviços
docker-compose up -d

# Ver logs
docker-compose logs -f

# Parar serviços
docker-compose down

# Rebuild containers
docker-compose up --build

# Acessar container
docker-compose exec backend bash
```

### Serviços

- **backend**: API Flask (porta 5000)
- **frontend**: Nginx + arquivos estáticos (porta 8080)
- **mysql**: Banco de dados (porta 3307)
- **redis**: Cache e filas (porta 6379)
- **minio**: Armazenamento (portas 9000-9001)
- **worker**: Processamento assíncrono

## 🔍 Monitoramento

### Health Checks
- Backend: http://localhost:5000/health
- Métricas: http://localhost:5000/metrics

### Logs
```bash
# Backend
docker-compose logs backend

# Todos os serviços
docker-compose logs

# Seguir logs em tempo real
docker-compose logs -f
```

## 🧪 Testes

```bash
# Executar testes
docker-compose exec backend python -m pytest

# Testes com coverage
docker-compose exec backend python -m pytest --cov=backend
```

## 📊 Banco de Dados

### Estrutura
- **users**: Usuários do sistema
- **history**: Histórico de propostas
- **email_queue**: Fila de emails
- **product_images**: Imagens de produtos
- **celery_tasks**: Tarefas assíncronas
- **audit_log**: Log de auditoria

### Migrações
```bash
# Aplicar migrações
docker-compose exec backend alembic upgrade head

# Criar nova migração
docker-compose exec backend alembic revision --autogenerate -m "descrição"
```

## 🚀 Deploy

### Produção
1. Configure variáveis de ambiente de produção
2. Use `docker-compose-prod.yml`
3. Configure SSL/TLS
4. Configure backup automático

### Backup
```bash
# Backup do banco
./scripts/backup.sh

# Restore
./scripts/restore.sh backup_file.sql
```

## 🤝 Contribuição

1. Fork o projeto
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Push para a branch
5. Abra um Pull Request

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo LICENSE para mais detalhes.

## 📞 Suporte

Para suporte técnico ou dúvidas:
- Email: vendas2@qualitec.ind.br
- Documentação: Veja os arquivos na pasta `/docs`

## 🔄 Changelog

Veja [CHANGELOG.md](CHANGELOG.md) para histórico de mudanças.

---

**Sistema Qualitec** - Desenvolvido para geração eficiente de propostas comerciais.