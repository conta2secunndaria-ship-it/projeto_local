# GitHub Copilot Instructions - Sistema Qualitec

## 🎯 Sobre o Projeto

Este é um sistema completo para geração de propostas comerciais em PDF e envio por email, desenvolvido com Flask (backend) e JavaScript (frontend).

## 🏗️ Arquitetura

### Backend (Python/Flask)
- **Framework**: Flask com JWT authentication
- **Banco de Dados**: MySQL com migrações Alembic
- **Cache/Filas**: Redis + Celery para processamento assíncrono
- **Email**: SendGrid para envio de emails
- **PDF**: ReportLab para geração de PDFs
- **Monitoramento**: Health checks e métricas

### Frontend (JavaScript)
- **Tecnologia**: JavaScript vanilla ES6+
- **Estrutura**: Componentes modulares
- **API**: Fetch API para comunicação com backend
- **Storage**: LocalStorage para dados temporários

### Infraestrutura
- **Containerização**: Docker + Docker Compose
- **Proxy**: Nginx para roteamento
- **Deploy**: Multi-stage builds

## 📁 Estrutura de Arquivos

```
projeto-5.1/
├── backend/                 # Código Python/Flask
│   ├── app.py              # Aplicação principal
│   ├── config.py           # Configurações
│   ├── database.py         # Conexão e modelos DB
│   ├── auth.py             # Autenticação JWT
│   ├── email_service.py    # Serviço de email
│   ├── models.py           # Modelos Pydantic
│   ├── tasks.py            # Tarefas Celery
│   └── monitoring.py       # Monitoramento
├── Frontend/               # Código JavaScript
│   ├── index.html          # Página principal
│   ├── style.css           # Estilos
│   └── src/                # Código JavaScript
│       ├── main.js         # Lógica principal
│       ├── config.js       # Configurações
│       └── components/     # Componentes
├── migrations/             # Migrações do banco
├── tests/                  # Testes automatizados
└── docker-compose.yml      # Configuração Docker
```

## 🔧 Convenções de Código

### Python/Flask
- **PEP 8**: Seguir padrões Python
- **Type Hints**: Usar type hints sempre que possível
- **Docstrings**: Documentar funções e classes
- **Error Handling**: Try/catch com logs apropriados
- **Validation**: Pydantic para validação de dados

### JavaScript
- **ES6+**: Usar sintaxe moderna
- **Modular**: Separar em componentes reutilizáveis
- **Async/Await**: Preferir sobre Promises
- **Error Handling**: Try/catch com feedback ao usuário
- **Comments**: Comentar código complexo

### Banco de Dados
- **Naming**: snake_case para tabelas e colunas
- **Indexes**: Criar índices para consultas frequentes
- **Migrations**: Usar Alembic para mudanças
- **Constraints**: Aplicar constraints apropriadas

## 🎨 Padrões de Design

### Backend
- **Repository Pattern**: Para acesso a dados
- **Service Layer**: Para lógica de negócio
- **Factory Pattern**: Para criação de objetos
- **Observer Pattern**: Para eventos

### Frontend
- **Component Pattern**: Componentes reutilizáveis
- **Observer Pattern**: Para comunicação entre componentes
- **Module Pattern**: Para organização de código
- **Singleton Pattern**: Para configurações globais

## 🔐 Segurança

### Autenticação
- **JWT**: Tokens com expiração
- **Rate Limiting**: Limite de requisições
- **CORS**: Configuração adequada
- **Validation**: Validação server-side

### Dados
- **Sanitização**: Limpar inputs do usuário
- **Encryption**: Criptografar dados sensíveis
- **Logs**: Log de ações importantes
- **Backup**: Backup regular do banco

## 📊 Monitoramento

### Métricas
- **Health Checks**: Endpoint `/health`
- **Performance**: Tempo de resposta
- **Errors**: Contagem de erros
- **Usage**: Estatísticas de uso

### Logs
- **Structured Logging**: JSON format
- **Log Levels**: DEBUG, INFO, WARNING, ERROR
- **Context**: Incluir contexto relevante
- **Rotation**: Rotação de logs

## 🧪 Testes

### Backend
- **Unit Tests**: Testes unitários com pytest
- **Integration Tests**: Testes de integração
- **API Tests**: Testes de endpoints
- **Coverage**: Manter cobertura > 80%

### Frontend
- **Unit Tests**: Testes de componentes
- **E2E Tests**: Testes end-to-end
- **Manual Tests**: Testes manuais
- **Cross-browser**: Testar em diferentes browsers

## 🚀 Deploy

### Docker
- **Multi-stage**: Builds otimizados
- **Security**: Imagens seguras
- **Size**: Imagens pequenas
- **Caching**: Cache de layers

### CI/CD
- **Automated Tests**: Testes automáticos
- **Code Quality**: Verificação de qualidade
- **Security Scan**: Verificação de segurança
- **Deploy**: Deploy automático

## 📝 Documentação

### Código
- **README**: Documentação principal
- **API Docs**: Documentação da API
- **Code Comments**: Comentários no código
- **Changelog**: Histórico de mudanças

### Usuário
- **User Guide**: Guia do usuário
- **FAQ**: Perguntas frequentes
- **Troubleshooting**: Solução de problemas
- **Support**: Informações de suporte

## 🎯 Objetivos do Sistema

1. **Usabilidade**: Interface intuitiva e responsiva
2. **Performance**: Resposta rápida e eficiente
3. **Confiabilidade**: Sistema estável e confiável
4. **Escalabilidade**: Suportar crescimento
5. **Manutenibilidade**: Código limpo e documentado
6. **Segurança**: Proteção de dados e usuários

## 🔄 Fluxo de Desenvolvimento

1. **Feature Branch**: Criar branch para feature
2. **Development**: Desenvolver com testes
3. **Code Review**: Revisar código
4. **Testing**: Testes automatizados
5. **Deploy**: Deploy em staging
6. **Production**: Deploy em produção

## 📞 Suporte

- **Email**: vendas2@qualitec.ind.br
- **Documentation**: README.md
- **Issues**: GitHub Issues
- **Wiki**: GitHub Wiki

---

**Sistema Qualitec** - Desenvolvimento guiado por IA com foco em qualidade e eficiência.