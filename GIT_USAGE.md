# Guia de Uso do Git - Sistema Qualitec

## 🎯 Fluxo de Trabalho Recomendado

### 1. Desenvolvimento Diário

```bash
# Verificar status
git status

# Adicionar mudanças
git add .

# Commit com mensagem descritiva
git commit -m "feat: adicionar nova funcionalidade de exportação"

# Enviar para repositório remoto
git push origin main
```

### 2. Trabalhando com Features

```bash
# Criar branch para nova feature
git checkout -b feature/nova-funcionalidade

# Fazer commits na branch
git add .
git commit -m "feat: implementar nova funcionalidade"

# Enviar branch para remoto
git push origin feature/nova-funcionalidade

# Voltar para main e fazer merge
git checkout main
git merge feature/nova-funcionalidade
git push origin main
```

## 📝 Convenções de Commit

### Formato
```
tipo: descrição breve

Descrição mais detalhada (opcional)

- Lista de mudanças
- Outras alterações
```

### Tipos de Commit
- `feat`: Nova funcionalidade
- `fix`: Correção de bug
- `docs`: Documentação
- `style`: Formatação, espaços, etc.
- `refactor`: Refatoração de código
- `test`: Adicionar ou corrigir testes
- `chore`: Tarefas de manutenção

### Exemplos
```bash
git commit -m "feat: adicionar sistema de notificações por email"
git commit -m "fix: corrigir erro de validação de CNPJ"
git commit -m "docs: atualizar README com instruções de deploy"
git commit -m "refactor: reorganizar estrutura de pastas do frontend"
```

## 🔄 Comandos Essenciais

### Verificação e Status
```bash
# Status atual
git status

# Ver mudanças não commitadas
git diff

# Ver histórico
git log --oneline

# Ver mudanças de um commit específico
git show <hash>
```

### Gerenciamento de Arquivos
```bash
# Adicionar arquivo específico
git add arquivo.txt

# Adicionar todos os arquivos
git add .

# Remover arquivo do staging
git reset HEAD arquivo.txt

# Desfazer mudanças em arquivo
git checkout -- arquivo.txt
```

### Branches
```bash
# Listar branches
git branch

# Criar nova branch
git branch nova-branch

# Trocar de branch
git checkout nova-branch

# Criar e trocar para nova branch
git checkout -b nova-branch

# Deletar branch local
git branch -d nova-branch

# Deletar branch remota
git push origin --delete nova-branch
```

### Sincronização
```bash
# Baixar mudanças do remoto
git pull origin main

# Enviar mudanças para remoto
git push origin main

# Ver diferenças com remoto
git fetch
git diff HEAD origin/main
```

## 🚨 Resolução de Problemas

### Conflitos de Merge
```bash
# Abrir arquivo com conflito
# Resolver conflitos manualmente
# Adicionar arquivo resolvido
git add arquivo.txt

# Finalizar merge
git commit
```

### Desfazer Commits
```bash
# Desfazer último commit (mantém mudanças)
git reset --soft HEAD~1

# Desfazer último commit (remove mudanças)
git reset --hard HEAD~1

# Alterar último commit
git commit --amend
```

### Recuperar Arquivos
```bash
# Ver arquivos deletados
git log --diff-filter=D --summary

# Recuperar arquivo deletado
git checkout <hash>~1 -- arquivo.txt
```

## 📊 Comandos Avançados

### Histórico e Busca
```bash
# Buscar por texto nos commits
git log --grep="texto"

# Ver mudanças em arquivo específico
git log --follow arquivo.txt

# Ver estatísticas de commits
git log --stat

# Ver gráfico de branches
git log --graph --oneline --all
```

### Stash (Guardar Mudanças Temporariamente)
```bash
# Guardar mudanças atuais
git stash

# Listar stashes
git stash list

# Aplicar último stash
git stash pop

# Aplicar stash específico
git stash apply stash@{0}
```

### Tags
```bash
# Criar tag
git tag v1.0.0

# Listar tags
git tag

# Enviar tags para remoto
git push origin --tags
```

## 🔧 Configurações Úteis

### Aliases Personalizados
```bash
# Adicionar aliases úteis
git config --global alias.st status
git config --global alias.co checkout
git config --global alias.br branch
git config --global alias.ci commit
git config --global alias.unstage 'reset HEAD --'
git config --global alias.last 'log -1 HEAD'
git config --global alias.visual '!gitk'
```

### Configurações de Segurança
```bash
# Verificar configurações
git config --list

# Configurar editor
git config --global core.editor "code --wait"

# Configurar merge tool
git config --global merge.tool vscode
```

## 📋 Checklist de Deploy

Antes de fazer deploy:

- [ ] Todos os testes passando
- [ ] Documentação atualizada
- [ ] Commits com mensagens claras
- [ ] Branch main estável
- [ ] Backup do banco de dados
- [ ] Variáveis de ambiente configuradas
- [ ] Logs verificados

## 🎯 Boas Práticas

1. **Commits Frequentes**: Faça commits pequenos e frequentes
2. **Mensagens Claras**: Use mensagens descritivas
3. **Branches**: Use branches para features e correções
4. **Pull Requests**: Sempre revise código antes de merge
5. **Backup**: Mantenha backup do repositório
6. **Documentação**: Mantenha README atualizado

---

**Sistema Qualitec** - Controle de versão profissional e organizado!
