# Melhorias no Docker Compose - Startup Robusto

## Data: 09/10/2025

## Resumo das Alterações

Este documento descreve as melhorias implementadas para tornar o startup do ambiente Docker mais robusto e confiável.

## 1. Script Wait-for-it.sh

### Arquivo: `scripts/wait-for-it.sh`

Criado um script robusto que aguarda serviços TCP ficarem disponíveis antes de iniciar aplicações dependentes.

**Características:**
- Aguarda conexão TCP estar disponível
- Timeout configurável
- Suporte para múltiplos serviços em cadeia
- Usado pelo backend e worker para aguardar MySQL e Redis

## 2. Healthchecks Implementados

### MySQL (`qualitec-mysql`)

```yaml
healthcheck:
  test: ["CMD", "mysqladmin", "ping", "-h", "localhost", "-u", "root", "-p${DB_PASSWORD:-nova_senha}"]
  interval: 10s
  timeout: 5s
  retries: 5
  start_period: 30s
```

**O que faz:**
- Verifica se o MySQL está aceitando conexões
- Aguarda 30 segundos antes de iniciar verificações
- Verifica a cada 10 segundos
- 5 tentativas antes de marcar como unhealthy

### Redis (`qualitec-redis`)

```yaml
healthcheck:
  test: ["CMD", "redis-cli", "ping"]
  interval: 5s
  timeout: 3s
  retries: 5
  start_period: 10s
```

**O que faz:**
- Verifica se o Redis está respondendo a comandos
- Aguarda 10 segundos antes de iniciar verificações
- Verifica a cada 5 segundos
- 5 tentativas antes de marcar como unhealthy

### Worker (`qualitec-worker`)

```yaml
healthcheck:
  test: ["CMD-SHELL", "celery -A backend.celery_app.celery inspect ping -d celery@$$HOSTNAME"]
  interval: 30s
  timeout: 10s
  retries: 3
  start_period: 40s
```

**O que faz:**
- Verifica se o Celery worker está respondendo
- Aguarda 40 segundos para o worker inicializar
- Verifica a cada 30 segundos
- 3 tentativas antes de marcar como unhealthy

## 3. Dependências com Condições de Saúde

### Backend

```yaml
depends_on:
  mysql:
    condition: service_healthy
  redis:
    condition: service_healthy
```

**Comportamento:**
- Backend só inicia após MySQL e Redis estarem healthy
- Garante que as conexões de banco e cache estejam disponíveis

### Worker

```yaml
depends_on:
  mysql:
    condition: service_healthy
  redis:
    condition: service_healthy
```

**Comportamento:**
- Worker só inicia após MySQL e Redis estarem healthy
- Garante que o Celery possa conectar ao broker (Redis) e ao banco

## 4. Comandos de Inicialização Aprimorados

### Backend

```bash
bash -c "/app/scripts/wait-for-it.sh mysql:3306 -t 60 --
         /app/scripts/wait-for-it.sh redis:6379 -t 30 --
         python -m backend.app"
```

**Fluxo:**
1. Aguarda MySQL na porta 3306 (timeout 60s)
2. Aguarda Redis na porta 6379 (timeout 30s)
3. Inicia a aplicação backend

### Worker

```bash
bash -c "/app/scripts/wait-for-it.sh mysql:3306 -t 60 --
         /app/scripts/wait-for-it.sh redis:6379 -t 30 --
         celery -A backend.celery_app.celery worker --loglevel=INFO"
```

**Fluxo:**
1. Aguarda MySQL na porta 3306 (timeout 60s)
2. Aguarda Redis na porta 6379 (timeout 30s)
3. Inicia o Celery worker

## 5. Melhorias no Dockerfile

Adicionado `netcat-openbsd` para suporte ao wait-for-it.sh:

```dockerfile
RUN apt-get update && apt-get install -y \
    gcc \
    default-libmysqlclient-dev \
    curl \
    netcat-openbsd \
    && rm -rf /var/lib/apt/lists/*
```

## Resultados

### Status dos Containers

Todos os containers agora iniciam de forma ordenada e saudável:

```
✓ qualitec-mysql     Up (healthy)
✓ qualitec-redis     Up (healthy)  
✓ qualitec-minio     Up
✓ qualitec-backend   Up (healthy)
✓ qualitec-worker    Up (healthy)
✓ qualitec-nginx     Up
```

### Ordem de Inicialização

1. **MySQL** e **Redis** iniciam primeiro
2. Aguardam até passarem nos healthchecks
3. **Backend** e **Worker** aguardam com wait-for-it.sh
4. **Backend** e **Worker** iniciam apenas quando tudo estiver pronto
5. **Nginx** inicia após o backend

## Benefícios

1. **Startup Confiável**: Nenhum serviço inicia antes das dependências estarem prontas
2. **Sem Race Conditions**: Eliminados erros de conexão durante o startup
3. **Recuperação Automática**: Healthchecks detectam falhas e marcam containers como unhealthy
4. **Monitoramento**: Docker consegue reportar o status real de cada serviço
5. **Logs Limpos**: Sem erros de "connection refused" nos logs de startup

## Solução do Problema do Worker Unhealthy

### Problema Identificado

O worker estava marcado como `unhealthy` porque:
- O Dockerfile tinha um healthcheck genérico para porta 5000 (do backend)
- O worker não expõe a porta 5000
- O healthcheck falhava constantemente

### Solução Implementada

- Adicionado healthcheck específico do Celery no docker-compose.yml
- O healthcheck agora usa `celery inspect ping` que verifica o worker real
- Container do worker agora reporta status correto

## Comandos Úteis

### Verificar status dos containers
```bash
docker ps --filter "name=qualitec"
```

### Verificar logs de um serviço
```bash
docker logs qualitec-worker --tail 50
docker logs qualitec-backend --tail 50
```

### Verificar healthcheck de um container
```bash
docker inspect qualitec-worker --format='{{json .State.Health}}' | ConvertFrom-Json
```

### Testar Celery worker manualmente
```bash
docker exec qualitec-worker celery -A backend.celery_app.celery inspect ping
```

### Reiniciar todo o ambiente
```bash
docker-compose down
docker-compose up -d
```

### Rebuildar imagens e reiniciar
```bash
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

## Próximos Passos (Recomendações)

1. **Adicionar healthcheck ao MinIO** para garantir disponibilidade de storage
2. **Implementar retry policy no Celery** com broker_connection_retry_on_startup=True
3. **Adicionar monitoring** com Prometheus/Grafana para métricas de saúde
4. **Implementar logs centralizados** com ELK stack ou similar
5. **Adicionar testes automatizados** de healthchecks no CI/CD

## Notas de Manutenção

- O script `wait-for-it.sh` precisa permissão de execução (já configurado no Dockerfile)
- Variáveis de ambiente devem estar configuradas no `.env`
- Timeouts podem ser ajustados conforme necessidade do ambiente
- Em produção, considere usar ferramenta de orquestração como Kubernetes com liveness/readiness probes



