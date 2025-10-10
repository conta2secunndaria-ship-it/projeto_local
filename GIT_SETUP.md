# Configuração do Git - Sistema Qualitec

## 📥 Instalação do Git

### Windows

1. **Download do Git**
   - Acesse: https://git-scm.com/download/win
   - Baixe a versão mais recente para Windows
   - Execute o instalador

2. **Configuração Inicial**
   ```bash
   git config --global user.name "Seu Nome"
   git config --global user.email "seu.email@exemplo.com"
   ```

3. **Verificar Instalação**
   ```bash
   git --version
   ```

### Alternativas

- **GitHub Desktop**: Interface gráfica para Git
  - Download: https://desktop.github.com/
  
- **Visual Studio Code**: Integração nativa com Git
  - Extensão Git integrada

## 🚀 Inicializar Repositório

Após instalar o Git, execute:

### Opção 1: Script Automático
```bash
# Execute o arquivo batch
init-git.bat
```

### Opção 2: Comandos Manuais
```bash
# Inicializar repositório
git init

# Adicionar arquivos
git add .

# Commit inicial
git commit -m "Initial commit: Sistema Qualitec"

# Configurar branch principal
git branch -M main
```

## 🔗 Conectar a Repositório Remoto

### GitHub
```bash
# Adicionar repositório remoto
git remote add origin https://github.com/usuario/projeto-qualitec.git

# Fazer push inicial
git push -u origin main
```

### GitLab
```bash
# Adicionar repositório remoto
git remote add origin https://gitlab.com/usuario/projeto-qualitec.git

# Fazer push inicial
git push -u origin main
```

## 📋 Comandos Git Úteis

### Básicos
```bash
# Status do repositório
git status

# Adicionar arquivos
git add .
git add arquivo.txt

# Commit
git commit -m "Mensagem do commit"

# Ver histórico
git log --oneline

# Ver diferenças
git diff
```

### Branches
```bash
# Criar nova branch
git checkout -b nova-feature

# Trocar de branch
git checkout main

# Listar branches
git branch

# Merge
git merge nova-feature
```

### Remoto
```bash
# Baixar mudanças
git pull origin main

# Enviar mudanças
git push origin main

# Ver repositórios remotos
git remote -v
```

## 🔒 Arquivos Ignorados

O arquivo `.gitignore` já está configurado para ignorar:

- Arquivos de ambiente (`.env`)
- Cache Python (`__pycache__/`)
- Arquivos gerados (`backend/generated/`)
- Logs (`*.log`)
- Arquivos temporários
- Dados do Docker

## 📁 Estrutura do Repositório

```
projeto-5.1/
├── .gitignore              # Arquivos ignorados
├── README.md               # Documentação principal
├── init-git.bat           # Script de inicialização
├── docker-compose.yml     # Configuração Docker
├── requirements.txt       # Dependências Python
├── backend/               # Código backend
│   ├── app.py
│   ├── config.py
│   ├── database.py
│   └── ...
├── Frontend/              # Código frontend
│   ├── index.html
│   ├── style.css
│   └── src/
└── migrations/            # Migrações do banco
```

## 🎯 Próximos Passos

1. **Instalar Git** (se ainda não instalado)
2. **Executar** `init-git.bat`
3. **Configurar** repositório remoto
4. **Fazer push** inicial
5. **Configurar** CI/CD (opcional)

## 📞 Suporte

Se encontrar problemas:

1. Verifique se o Git está instalado: `git --version`
2. Verifique as configurações: `git config --list`
3. Consulte a documentação oficial: https://git-scm.com/doc

---

**Sistema Qualitec** - Controle de versão configurado e pronto para uso!
