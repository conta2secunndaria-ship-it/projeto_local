# 📐 Technical Overview - Qualitec v2.0

## Arquitetura Geral

```
┌─────────────────────────────────────────────────────────┐
│                    NGINX (Port 8080/80/443)             │
│  - Serve frontend static files                          │
│  - Reverse proxy para /api/* e /media/*                 │
│  - Rate limiting & Security headers                     │
│  - SSL/TLS termination                                  │
└────────────┬────────────────────────────────────────────┘
             │
┌────────────▼────────────────────────────────────────────┐
│              FLASK BACKEND (Port 5000)                  │
│  - RESTful API                                          │
│  - JWT Authentication & RBAC                            │
│  - Pydantic validation                                  │
│  - Prometheus metrics                                   │
│  - Health checks                                        │
└──┬────────┬──────────┬──────────┬───────────────────────┘
   │        │          │          │
   │        │          │          └─────────┐
   │        │          │                    │
┌──▼────┐ ┌─▼──────┐ ┌─▼────────┐   ┌─────▼──────┐
│ MySQL │ │ Redis  │ │  MinIO   │   │   Celery   │
│ (3307)│ │ (6379) │ │ (9000)   │   │   Workers  │
└───────┘ └────────┘ └──────────┘   └────────────┘
  │           │          │                   │
  │           │          │                   │
  ▼           ▼          ▼                   ▼
Data        Queue     Object              Tasks
Storage     Broker    Storage            - PDF gen
                                         - Email
                                         - Cleanup
```

## Stack Tecnológica

### Backend
- **Framework:** Flask 3.0
- **Language:** Python 3.11
- **Auth:** PyJWT + bcrypt
- **Validation:** Pydantic 2.5
- **Task Queue:** Celery 5.3 + Redis
- **PDF Generation:** ReportLab 4.2
- **Monitoring:** prometheus-client
- **Testing:** pytest + pytest-cov

### Frontend
- **HTML5/CSS3/JavaScript Vanilla**
- **No frameworks** - Pure JS para máxima performance
- **Responsive design**

### Infrastructure
- **Containerization:** Docker + Docker Compose
- **Web Server:** Nginx 1.27
- **Database:** MySQL 8.0
- **Cache/Queue:** Redis 7
- **Object Storage:** MinIO
- **CI/CD:** GitHub Actions

## Database Schema

### `users`
```sql
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    cnpj CHAR(14) NOT NULL UNIQUE,
    nome VARCHAR(255) NOT NULL,
    password_hash VARCHAR(255) NULL,
    role ENUM('admin','sales','viewer') DEFAULT 'sales',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);
```

### `history`
```sql
CREATE TABLE history (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    cnpj CHAR(14) NOT NULL,
    pessoa VARCHAR(255) NOT NULL,
    nome VARCHAR(255) NOT NULL,
    acao ENUM('download','email') NOT NULL,
    produtos JSON NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### `email_queue`
```sql
CREATE TABLE email_queue (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    to_email VARCHAR(255) NOT NULL,
    subject VARCHAR(500) NOT NULL,
    body TEXT NOT NULL,
    attachment_path VARCHAR(1024) NULL,
    cnpj CHAR(14) NULL,
    status ENUM('pending','sent','failed','retry') DEFAULT 'pending',
    attempts INT DEFAULT 0,
    max_attempts INT DEFAULT 3,
    last_error TEXT NULL,
    scheduled_at TIMESTAMP NULL,
    sent_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);
```

### `celery_tasks`
```sql
CREATE TABLE celery_tasks (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    task_id VARCHAR(255) NOT NULL UNIQUE,
    task_name VARCHAR(255) NOT NULL,
    status ENUM('pending','started','success','failure','retry') DEFAULT 'pending',
    result JSON NULL,
    error TEXT NULL,
    user_id INT NULL,
    cnpj CHAR(14) NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);
```

### `audit_log`
```sql
CREATE TABLE audit_log (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NULL,
    cnpj CHAR(14) NULL,
    action VARCHAR(100) NOT NULL,
    resource_type VARCHAR(100) NULL,
    resource_id VARCHAR(255) NULL,
    ip_address VARCHAR(45) NULL,
    user_agent TEXT NULL,
    details JSON NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### `product_images`
```sql
CREATE TABLE product_images (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    filename VARCHAR(255) NOT NULL UNIQUE,
    url VARCHAR(1024) NOT NULL,
    mime VARCHAR(100) NOT NULL,
    size_bytes INT NOT NULL,
    width INT NULL,
    height INT NULL,
    sha256 CHAR(64) NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## API Design Principles

### REST Conventions
- **GET** - Read data
- **POST** - Create/Execute
- **PUT** - Update (full)
- **PATCH** - Update (partial)
- **DELETE** - Remove

### Response Format
```json
{
  "status": "ok|error",
  "data": { ... },
  "error": "message",
  "details": [ ... ]
}
```

### HTTP Status Codes
- **200** - Success
- **201** - Created
- **202** - Accepted (async)
- **400** - Bad Request (validation error)
- **401** - Unauthorized (missing/invalid token)
- **403** - Forbidden (insufficient permissions)
- **404** - Not Found
- **429** - Too Many Requests (rate limit)
- **500** - Internal Server Error

## Authentication Flow

```
┌─────────┐                ┌─────────┐
│ Client  │                │ Backend │
└────┬────┘                └────┬────┘
     │                          │
     │  POST /api/auth/login    │
     ├─────────────────────────►│
     │  { cnpj, nome, password} │
     │                          │
     │◄─────────────────────────┤
     │  { access_token,         │
     │    refresh_token }       │
     │                          │
     │  GET /api/history        │
     │  Authorization: Bearer   │
     ├─────────────────────────►│
     │                          │
     │◄─────────────────────────┤
     │  { items: [...] }        │
     │                          │
     │  (token expired)         │
     │  POST /api/auth/refresh  │
     ├─────────────────────────►│
     │  { refresh_token }       │
     │                          │
     │◄─────────────────────────┤
     │  { access_token }        │
     └──────────────────────────┘
```

## JWT Token Structure

```json
{
  "user_id": 1,
  "cnpj": "09117117000124",
  "nome": "João Silva",
  "role": "sales",
  "type": "access|refresh",
  "iat": 1704556800,
  "exp": 1704560400
}
```

## Celery Tasks Architecture

```
┌──────────────┐
│   API Call   │
└──────┬───────┘
       │
       │ 1. Queue task
       ▼
┌──────────────┐     2. Store in DB
│    Redis     │────────────────────┐
│  Task Queue  │                    │
└──────┬───────┘                    │
       │                            ▼
       │ 3. Worker picks   ┌────────────────┐
       ▼                   │ celery_tasks   │
┌──────────────┐           │    table       │
│    Celery    │           └────────────────┘
│    Worker    │                    │
└──────┬───────┘                    │
       │                            │
       │ 4. Execute                 │
       │    (generate PDF,          │
       │     send email, etc)       │
       │                            │
       │ 5. Update status           │
       └───────────────────────────►│
                                    │
       6. Client polls              │
          GET /api/tasks/<id>       │
       ◄────────────────────────────┘
```

## Security Layers

### Layer 1: Network (Nginx)
- Rate limiting por IP
- Request size limits
- Connection limits
- DDoS protection básico

### Layer 2: Application (Flask)
- JWT validation
- RBAC authorization
- Input validation (Pydantic)
- CORS policy
- Security headers

### Layer 3: Data (MySQL)
- Parameterized queries
- No raw SQL from user input
- Access control per CNPJ
- Audit logging

### Layer 4: Infrastructure (Docker)
- Isolated containers
- No root processes
- Secrets via env vars
- Limited exposed ports

## Rate Limiting Strategy

```python
# Rate limits por endpoint (requests/window)
'/api/auth/login':          5 req/60s   # Prevent brute force
'/api/auth/register':       10 req/60s  # Prevent spam
'/api/proposal/pdf':        30 req/60s  # Resource intensive
'/api/proposal/email':      10 req/60s  # Email quota
'/api/history':             120 req/60s # Read operations
```

## Monitoring Metrics

### Application Metrics
- `http_requests_total{method, endpoint, status}`
- `http_request_duration_seconds{method, endpoint}`
- `pdf_generation_total{status}`
- `emails_sent_total{status}`
- `active_users`
- `database_connections`

### System Metrics (via node_exporter)
- CPU usage
- Memory usage
- Disk I/O
- Network traffic

### Business Metrics
- Proposals created per day
- PDFs generated per day
- Emails sent per day
- User registrations
- Failed operations

## Performance Considerations

### Optimizations Implemented
1. **Async PDF Generation** - Celery workers
2. **Connection Pooling** - MySQL connections
3. **Redis Caching** - Session & rate limit data
4. **Static File Caching** - Nginx cache headers
5. **JSON Response Compression** - Gzip enabled
6. **Database Indexes** - On frequently queried columns

### Bottlenecks to Monitor
1. **PDF Generation** - CPU intensive
2. **Email Sending** - I/O bound
3. **Database Queries** - Check slow query log
4. **Redis Memory** - Monitor usage
5. **Disk Space** - Generated files & logs

## Scaling Strategies

### Vertical Scaling (Single Server)
- Increase MySQL buffer pool
- Add more Celery workers
- Increase Redis memory
- Add more CPU/RAM

### Horizontal Scaling (Multiple Servers)
```
       ┌──────────────┐
       │ Load Balancer│
       └──────┬───────┘
              │
    ┌─────────┼─────────┐
    │         │         │
┌───▼───┐ ┌───▼───┐ ┌───▼───┐
│Backend│ │Backend│ │Backend│
│   1   │ │   2   │ │   3   │
└───┬───┘ └───┬───┘ └───┬───┘
    │         │         │
    └─────────┼─────────┘
              │
    ┌─────────┼─────────┐
    │         │         │
┌───▼───┐ ┌───▼───┐ ┌───▼───┐
│ MySQL │ │ Redis │ │ MinIO │
│ Master│ │Cluster│ │Cluster│
└───────┘ └───────┘ └───────┘
```

## Testing Strategy

### Unit Tests
- Individual functions
- Models validation
- Auth logic
- Utils

### Integration Tests
- API endpoints
- Database operations
- Celery tasks
- Email sending

### E2E Tests
- Full user flows
- Login → Browse → PDF → Email
- Admin operations

### Load Tests (Planned)
- Simulate 100 concurrent users
- Test rate limiting
- Measure response times
- Identify bottlenecks

## Disaster Recovery

### Backup Strategy
- **Daily:** Full MySQL dump
- **Hourly:** Incremental backups
- **Real-time:** MinIO replication
- **Retention:** 30 days local, 1 year S3

### Recovery Time Objectives
- **RTO:** 1 hour (max downtime)
- **RPO:** 1 hour (max data loss)

### Failover Procedures
1. Restore from most recent backup
2. Verify data integrity
3. Update DNS if needed
4. Test all critical endpoints
5. Notify stakeholders

## Security Checklist

- [x] JWT authentication
- [x] Password hashing (bcrypt)
- [x] HTTPS/TLS
- [x] Security headers
- [x] Input validation
- [x] SQL injection protection
- [x] XSS protection
- [x] CSRF protection
- [x] Rate limiting
- [x] IP banning
- [x] Audit logging
- [x] Secrets management
- [x] CORS policy
- [x] Role-based access

## Known Limitations

1. **Single Database** - No read replicas yet
2. **File Storage** - Local disk, not distributed
3. **Session Management** - Stateless JWT only
4. **Search** - No full-text search engine
5. **Analytics** - Basic metrics only

## Future Enhancements

### High Priority
- [ ] Two-factor authentication (2FA)
- [ ] Webhook notifications
- [ ] Advanced search (Elasticsearch)
- [ ] Real-time updates (WebSockets)
- [ ] Mobile app API

### Medium Priority
- [ ] Multi-language support (i18n)
- [ ] Advanced analytics dashboard
- [ ] PDF templates customization
- [ ] Bulk operations
- [ ] API versioning

### Low Priority
- [ ] GraphQL API
- [ ] Machine learning insights
- [ ] Blockchain integration
- [ ] Voice assistant integration

## Compliance

### LGPD (Lei Geral de Proteção de Dados)
- User data encrypted at rest
- Access logs maintained
- Data retention policies
- Right to erasure support
- Consent management

### Security Standards
- OWASP Top 10 protections
- Industry best practices
- Regular security audits
- Penetration testing

## Contact & Support

**Development Team:**
- Architecture: Principal Engineer
- Backend: Python Developers
- Frontend: JavaScript Developers
- DevOps: Infrastructure Team

**Production Support:**
- Email: vendas2@qualitec.ind.br
- Phone: (11) 3902-3032
- On-call: 24/7 (critical issues)

---

**Document Version:** 2.0.0  
**Last Updated:** 2024-01-06  
**Maintained By:** Qualitec Dev Team

