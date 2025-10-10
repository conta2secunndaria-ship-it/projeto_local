# Guia Rápido - Docker com Startup Robusto

## 🚀 Início Rápido

### Desenvolvimento

```bash
# 1. Copiar arquivo de variáveis de ambiente (se ainda não existir)
cp env.example .env

# 2. Editar .env com suas configurações
notepad .env

# 3. Iniciar todos os serviços
docker-compose up -d

# 4. Verificar status dos serviços
docker-compose ps

# 5. Ver logs (opcional)
docker-compose logs -f
```

### Produção

```bash
# 1. Usar arquivo de produção
docker-compose -f docker-compose-prod.yml up -d

# 2. Verificar status
docker-compose -f docker-compose-prod.yml ps
```

## 📊 Verificando Saúde dos Serviços

### Verificar todos os containers

```bash
docker ps --filter "name=qualitec"
```

**Status esperado:**
- ✅ qualitec-mysql: `Up X minutes (healthy)`
- ✅ qualitec-redis: `Up X minutes (healthy)`
- ✅ qualitec-backend: `Up X minutes (healthy)`
- ✅ qualitec-worker: `Up X minutes (healthy)`
- ✅ qualitec-nginx: `Up X minutes`
- ✅ qualitec-minio: `Up X minutes`

### Verificar Backend

```bash
# Via browser ou curl
curl http://localhost:5000/health

# Via PowerShell
Invoke-WebRequest -Uri http://localhost:5000/health -UseBasicParsing
```

**Resposta esperada:**
```json
{
  "environment": "development",
  "services": {
    "celery": {
      "message": "Celery OK (1 workers)",
      "status": "ok"
    },
    "database": {
      "status": "ok"
    }
  },
  "status": "ok"
}
```

### Verificar Worker (Celery)

```bash
docker exec qualitec-worker celery -A backend.celery_app.celery inspect ping
```

**Resposta esperada:**
```
-> celery@XXXX: OK
    pong

1 node online.
```

## 🔍 Logs e Troubleshooting

### Ver logs de um serviço específico

```bash
# Backend
docker logs qualitec-backend --tail 50 -f

# Worker
docker logs qualitec-worker --tail 50 -f

# MySQL
docker logs qualitec-mysql --tail 50

# Redis
docker logs qualitec-redis --tail 50
```

### Ver logs de todos os serviços

```bash
docker-compose logs -f
```

### Verificar healthcheck de um container

```bash
# PowerShell
docker inspect qualitec-worker --format='{{json .State.Health}}' | ConvertFrom-Json

# Bash/Linux
docker inspect qualitec-worker --format='{{json .State.Health}}' | jq
```

## 🛠️ Problemas Comuns

### Container fica em estado "starting" por muito tempo

**Causa:** Aguardando healthcheck dos serviços dependentes

**Solução:**
1. Verificar logs do MySQL e Redis
2. Aguardar o `start_period` do healthcheck (30-40s)
3. Se continuar, verificar conectividade de rede

```bash
docker-compose logs mysql redis
```

### Worker fica "unhealthy"

**Causa:** Healthcheck do Celery não está respondendo

**Solução:**
1. Verificar logs do worker
2. Confirmar que Redis está acessível
3. Testar manualmente o comando de ping

```bash
docker logs qualitec-worker
docker exec qualitec-worker celery -A backend.celery_app.celery inspect ping
```

### Backend não conecta ao MySQL

**Causa:** MySQL ainda está inicializando ou credenciais incorretas

**Solução:**
1. Verificar variáveis no `.env`
2. Verificar logs do MySQL
3. Testar conexão manualmente

```bash
docker logs qualitec-mysql
docker exec qualitec-mysql mysql -u root -p${DB_PASSWORD} -e "SELECT 1"
```

### "Connection refused" nos logs

**Causa:** Serviço dependente ainda não está pronto

**Solução:**
- Isso é normal durante o startup inicial
- O wait-for-it.sh irá aguardar automaticamente
- Se persistir, verificar healthchecks

### Erro "version is obsolete"

**Causa:** Docker Compose 2.x não precisa do atributo version

**Solução:**
- Aviso pode ser ignorado
- Já foi removido dos arquivos atualizados

## 🔄 Reiniciar Serviços

### Reiniciar um serviço específico

```bash
docker-compose restart backend
docker-compose restart worker
```

### Reiniciar tudo

```bash
docker-compose restart
```

### Reiniciar com rebuild (após mudanças no código)

```bash
docker-compose down
docker-compose build
docker-compose up -d
```

### Reiniciar do zero (CUIDADO: Remove volumes)

```bash
# ATENÇÃO: Isso apaga o banco de dados!
docker-compose down -v
docker-compose up -d
```

## 📦 Rebuild e Update

### Rebuild após mudanças no Dockerfile

```bash
docker-compose build --no-cache
docker-compose up -d
```

### Update de apenas um serviço

```bash
docker-compose up -d --build backend
```

### Pull de novas imagens

```bash
docker-compose pull
docker-compose up -d
```

## 🎯 Comandos Úteis

### Executar comando em container

```bash
# Python shell no backend
docker exec -it qualitec-backend python

# MySQL shell
docker exec -it qualitec-mysql mysql -u root -p

# Redis CLI
docker exec -it qualitec-redis redis-cli

# Bash no container
docker exec -it qualitec-backend bash
```

### Ver recursos usados

```bash
docker stats
```

### Limpar recursos não utilizados

```bash
# Remove containers parados
docker container prune

# Remove imagens não usadas
docker image prune

# Remove tudo não usado
docker system prune -a
```

## 📈 Monitoramento

### Flower (Worker Monitor) - Produção

Acesse: `http://localhost:5555`

### Ver tasks em execução

```bash
docker exec qualitec-worker celery -A backend.celery_app.celery inspect active
```

### Ver tasks agendadas

```bash
docker exec qualitec-worker celery -A backend.celery_app.celery inspect scheduled
```

### Ver workers registrados

```bash
docker exec qualitec-worker celery -A backend.celery_app.celery inspect registered
```

## 🔐 Segurança

### Alterar senhas padrão

Edite o arquivo `.env`:

```bash
DB_PASSWORD=sua_senha_forte_aqui
MINIO_ROOT_PASSWORD=outra_senha_forte
JWT_SECRET_KEY=chave_secreta_de_pelo_menos_32_caracteres
```

### Recriar serviços após mudança de senhas

```bash
docker-compose down
docker-compose up -d
```

## 📚 Arquivos Importantes

- `docker-compose.yml` - Configuração de desenvolvimento
- `docker-compose-prod.yml` - Configuração de produção
- `Dockerfile` - Imagem do backend/worker
- `scripts/wait-for-it.sh` - Script de espera de serviços
- `.env` - Variáveis de ambiente (não commitar!)
- `env.example` - Exemplo de variáveis

## 🆘 Suporte

### Documentação completa

- `DOCKER_IMPROVEMENTS.md` - Detalhes das melhorias implementadas
- `README.md` - Documentação geral do projeto
- `TECHNICAL_OVERVIEW.md` - Visão técnica do sistema

### Logs completos para debug

```bash
docker-compose logs > logs-completos.txt
```

### Informações do sistema

```bash
docker version
docker-compose version
docker info
```

## ✅ Checklist de Deploy

- [ ] Arquivo `.env` configurado com senhas fortes
- [ ] Variável `ENV=production` definida
- [ ] Backup dos volumes configurado
- [ ] SSL/TLS configurado (produção)
- [ ] Firewall configurado
- [ ] Monitoramento ativo
- [ ] Testes de healthcheck passando
- [ ] Logs sendo coletados



