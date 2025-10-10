# Guia de Contribuição - Sistema Qualitec

## 🤝 Como Contribuir

Obrigado por considerar contribuir com o Sistema Qualitec! Este documento fornece diretrizes para contribuições.

## 📋 Pré-requisitos

- Python 3.11+
- Docker e Docker Compose
- Git
- Conhecimento básico de Flask e JavaScript

## 🚀 Configuração do Ambiente

### 1. Fork e Clone
```bash
# Fork o repositório no GitHub
# Clone seu fork
git clone https://github.com/SEU_USUARIO/projeto-5.1.git
cd projeto-5.1
```

### 2. Configurar Ambiente
```bash
# Copiar arquivo de ambiente
cp env.example .env

# Editar configurações
# Iniciar serviços
docker-compose up -d
```

### 3. Verificar Instalação
```bash
# Testar backend
curl http://localhost:5000/health

# Testar frontend
# Acessar http://localhost:8080
```

## 🔄 Fluxo de Contribuição

### 1. Criar Branch
```bash
# Criar branch para feature
git checkout -b feature/nova-funcionalidade

# Ou para correção
git checkout -b fix/corrigir-bug
```

### 2. Desenvolver
- Faça mudanças pequenas e focadas
- Escreva código limpo e documentado
- Adicione testes quando apropriado
- Siga as convenções de código

### 3. Testar
```bash
# Testes backend
docker-compose exec backend python -m pytest

# Testes frontend (manual)
# Testar funcionalidades no browser
```

### 4. Commit
```bash
# Adicionar arquivos
git add .

# Commit com mensagem clara
git commit -m "feat: adicionar nova funcionalidade de exportação"
```

### 5. Push e Pull Request
```bash
# Enviar branch
git push origin feature/nova-funcionalidade

# Criar Pull Request no GitHub
```

## 📝 Convenções de Código

### Python/Flask
```python
# Usar type hints
def create_user(user_data: dict) -> User:
    """Criar novo usuário no sistema."""
    try:
        # Validação
        user = UserCreate(**user_data)
        
        # Lógica de negócio
        with get_db_cursor() as (conn, cur):
            cur.execute(
                "INSERT INTO users (cnpj, nome) VALUES (%s, %s)",
                (user.cnpj, user.nome)
            )
            return User(id=cur.lastrowid, **user.dict())
    except Exception as e:
        logger.error(f"Erro ao criar usuário: {e}")
        raise
```

### JavaScript
```javascript
// Usar async/await
async function createUser(userData) {
    try {
        const response = await fetch('/api/users', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(userData)
        });
        
        if (!response.ok) {
            throw new Error('Erro ao criar usuário');
        }
        
        return await response.json();
    } catch (error) {
        console.error('Erro:', error);
        throw error;
    }
}
```

### Mensagens de Commit
```
tipo: descrição breve

Descrição mais detalhada (opcional)

- Lista de mudanças
- Outras alterações

Closes #123
```

**Tipos:**
- `feat`: Nova funcionalidade
- `fix`: Correção de bug
- `docs`: Documentação
- `style`: Formatação
- `refactor`: Refatoração
- `test`: Testes
- `chore`: Manutenção

## 🧪 Testes

### Backend
```python
# tests/test_api.py
def test_create_user():
    """Teste de criação de usuário."""
    user_data = {
        "cnpj": "12345678000123",
        "nome": "Teste"
    }
    
    response = client.post("/api/users", json=user_data)
    assert response.status_code == 201
    assert response.json()["cnpj"] == "12345678000123"
```

### Frontend
```javascript
// Testes manuais recomendados
// 1. Testar login/logout
// 2. Testar geração de PDF
// 3. Testar envio de email
// 4. Testar histórico
// 5. Testar responsividade
```

## 📊 Code Review

### Checklist para Revisores
- [ ] Código segue convenções
- [ ] Testes passam
- [ ] Documentação atualizada
- [ ] Performance adequada
- [ ] Segurança verificada
- [ ] Compatibilidade mantida

### Checklist para Autores
- [ ] Código testado
- [ ] Documentação atualizada
- [ ] Commits organizados
- [ ] PR descrito claramente
- [ ] Conflitos resolvidos

## 🐛 Reportar Bugs

### Template de Bug Report
```markdown
**Descrição**
Descrição clara do bug.

**Passos para Reproduzir**
1. Vá para '...'
2. Clique em '...'
3. Veja o erro

**Comportamento Esperado**
O que deveria acontecer.

**Comportamento Atual**
O que está acontecendo.

**Screenshots**
Se aplicável.

**Ambiente**
- OS: Windows 10
- Browser: Chrome 91
- Versão: 1.0.0
```

## 💡 Sugerir Features

### Template de Feature Request
```markdown
**Funcionalidade**
Descrição da funcionalidade.

**Problema que Resolve**
Qual problema resolve.

**Solução Proposta**
Como implementar.

**Alternativas Consideradas**
Outras opções.

**Contexto Adicional**
Informações extras.
```

## 📚 Documentação

### Atualizar Documentação
- README.md para mudanças principais
- Comentários no código
- Docstrings em Python
- JSDoc em JavaScript

### Exemplos
```python
def generate_pdf(proposal_data: dict) -> bytes:
    """
    Gera PDF da proposta.
    
    Args:
        proposal_data: Dados da proposta
        
    Returns:
        bytes: PDF gerado
        
    Raises:
        ValueError: Se dados inválidos
        PDFError: Se erro na geração
    """
    # Implementação
```

## 🔒 Segurança

### Relatórios de Segurança
- Email: vendas2@qualitec.ind.br
- Assunto: [SECURITY] Descrição do problema
- Incluir detalhes técnicos
- Não divulgar publicamente

### Boas Práticas
- Validar inputs
- Sanitizar dados
- Usar HTTPS
- Logs de segurança
- Atualizações regulares

## 🎯 Roadmap

### Próximas Features
- [ ] Sistema de notificações
- [ ] Relatórios avançados
- [ ] API mobile
- [ ] Integração com CRM
- [ ] Dashboard analytics

### Melhorias Técnicas
- [ ] Testes automatizados
- [ ] CI/CD completo
- [ ] Monitoramento avançado
- [ ] Cache inteligente
- [ ] Otimizações de performance

## 📞 Suporte

### Canais de Comunicação
- **Issues**: GitHub Issues
- **Email**: vendas2@qualitec.ind.br
- **Documentação**: README.md

### Horários de Suporte
- Segunda a Sexta: 9h às 18h
- Resposta em até 24h

## 📄 Licença

Este projeto está sob a licença MIT. Veja [LICENSE](LICENSE) para detalhes.

## 🙏 Agradecimentos

Obrigado a todos os contribuidores que ajudam a melhorar o Sistema Qualitec!

---

**Sistema Qualitec** - Contribuindo para um sistema melhor e mais eficiente!
