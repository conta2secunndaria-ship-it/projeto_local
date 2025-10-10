# Suporte - Sistema Qualitec

## 🆘 Como Obter Ajuda

### 📧 Email de Suporte
- **Email**: vendas2@qualitec.ind.br
- **Assunto**: [SUPPORT] Sua questão
- **Resposta**: Em até 24 horas

### 🐛 Reportar Bugs
- Use o [GitHub Issues](https://github.com/qualitec/projeto-5.1/issues)
- Siga o template de bug report
- Inclua logs e screenshots

### 💡 Sugerir Features
- Use o [GitHub Issues](https://github.com/qualitec/projeto-5.1/issues)
- Siga o template de feature request
- Descreva o problema que resolve

## 📚 Documentação

### Guias Principais
- [README.md](README.md) - Documentação principal
- [QUICKSTART.md](QUICKSTART.md) - Guia de início rápido
- [DEPLOYMENT.md](DEPLOYMENT.md) - Guia de deploy
- [CONTRIBUTING.md](CONTRIBUTING.md) - Guia de contribuição

### Documentação Técnica
- [TECHNICAL_OVERVIEW.md](TECHNICAL_OVERVIEW.md) - Visão técnica
- [CHANGELOG.md](CHANGELOG.md) - Histórico de mudanças
- [API Documentation](docs/api.md) - Documentação da API

## 🔧 Solução de Problemas

### Problemas Comuns

#### Docker não inicia
```bash
# Verificar se Docker está rodando
docker --version
docker-compose --version

# Reiniciar Docker
docker-compose down
docker-compose up -d
```

#### Erro de CORS
```bash
# Verificar configuração CORS
grep -r "CORS_ORIGINS" .env

# Reiniciar backend
docker-compose restart backend
```

#### Erro de banco de dados
```bash
# Verificar conexão MySQL
docker-compose exec mysql mysql -u root -p

# Recriar banco
docker-compose down -v
docker-compose up -d
```

#### Erro de email
```bash
# Verificar configuração SendGrid
grep -r "SENDGRID_API_KEY" .env

# Testar envio
docker-compose exec backend python -c "from email_service import EmailService; print('OK')"
```

### Logs e Debugging

#### Ver logs do sistema
```bash
# Todos os serviços
docker-compose logs

# Serviço específico
docker-compose logs backend
docker-compose logs frontend
docker-compose logs mysql
```

#### Debug do backend
```bash
# Acessar container
docker-compose exec backend bash

# Verificar configurações
python -c "from config import settings; print(settings.dict())"
```

#### Debug do frontend
```bash
# Abrir console do browser
# Verificar erros JavaScript
# Verificar requisições de rede
```

## 🚀 Deploy e Produção

### Checklist de Deploy
- [ ] Variáveis de ambiente configuradas
- [ ] Banco de dados migrado
- [ ] SSL/TLS configurado
- [ ] Backup configurado
- [ ] Monitoramento ativo
- [ ] Logs configurados

### Configuração de Produção
```bash
# Usar docker-compose-prod.yml
docker-compose -f docker-compose-prod.yml up -d

# Verificar saúde
curl http://localhost:5000/health
```

## 📊 Monitoramento

### Health Checks
- **Backend**: http://localhost:5000/health
- **Métricas**: http://localhost:5000/metrics
- **Frontend**: http://localhost:8080

### Logs Importantes
- **Aplicação**: `docker-compose logs backend`
- **Banco**: `docker-compose logs mysql`
- **Nginx**: `docker-compose logs frontend`

## 🔒 Segurança

### Configurações de Segurança
- [ ] JWT configurado
- [ ] CORS configurado
- [ ] Rate limiting ativo
- [ ] HTTPS em produção
- [ ] Senhas fortes
- [ ] Backup seguro

### Reportar Vulnerabilidades
- Email: vendas2@qualitec.ind.br
- Assunto: [SECURITY] Descrição
- Não divulgue publicamente

## 📞 Contato

### Equipe de Suporte
- **Email**: vendas2@qualitec.ind.br
- **Horário**: Segunda a Sexta, 9h às 18h
- **Resposta**: Em até 24 horas

### Canais de Comunicação
- **GitHub Issues**: Para bugs e features
- **Email**: Para suporte geral
- **Documentação**: Para dúvidas técnicas

## 🎯 FAQ

### Perguntas Frequentes

**Q: Como resetar a senha do admin?**
A: Execute `docker-compose exec backend python -c "from database import reset_admin_password; reset_admin_password()"`

**Q: Como fazer backup do banco?**
A: Execute `./scripts/backup.sh`

**Q: Como atualizar o sistema?**
A: Execute `git pull && docker-compose up --build -d`

**Q: Como ver logs em tempo real?**
A: Execute `docker-compose logs -f`

**Q: Como acessar o banco de dados?**
A: Execute `docker-compose exec mysql mysql -u root -p`

## 📋 Checklist de Suporte

### Antes de Pedir Ajuda
- [ ] Verifiquei a documentação
- [ ] Verifiquei os logs
- [ ] Testei em ambiente limpo
- [ ] Incluí informações relevantes
- [ ] Descrevi o problema claramente

### Informações a Incluir
- [ ] Versão do sistema
- [ ] Sistema operacional
- [ ] Logs de erro
- [ ] Passos para reproduzir
- [ ] Screenshots (se aplicável)

---

**Sistema Qualitec** - Suporte técnico de qualidade!
