# 🔧 Guia de Instalação do Git - Windows

## 🚨 Problema Detectado

O Git foi instalado, mas não está disponível no PATH do sistema. Vamos resolver isso!

## 🔍 Verificação da Instalação

### 1. Verificar se o Git foi instalado
```powershell
# Verificar instalação padrão
Test-Path "C:\Program Files\Git\bin\git.exe"

# Verificar instalação 32-bit
Test-Path "C:\Program Files (x86)\Git\bin\git.exe"

# Verificar GitHub Desktop
Test-Path "C:\Users\$env:USERNAME\AppData\Local\GitHubDesktop\bin\git.exe"
```

### 2. Verificar PATH
```powershell
# Ver variáveis de ambiente
$env:PATH -split ';' | Where-Object { $_ -like '*git*' }
```

## 🛠️ Soluções

### Opção 1: Reinstalar Git (Recomendado)

1. **Download**: https://git-scm.com/download/win
2. **Instalar** com as seguintes opções:
   - ✅ "Git from the command line and also from 3rd-party software"
   - ✅ "Use the OpenSSL library"
   - ✅ "Checkout Windows-style, commit Unix-style line endings"
   - ✅ "Use Windows' default console window"
   - ✅ "Enable file system caching"

3. **Reiniciar** o terminal/PowerShell

### Opção 2: Adicionar ao PATH Manualmente

Se o Git está instalado mas não no PATH:

```powershell
# Encontrar onde está instalado
Get-ChildItem -Path "C:\Program Files" -Name "*git*" -Directory
Get-ChildItem -Path "C:\Program Files (x86)" -Name "*git*" -Directory

# Adicionar ao PATH (substitua pelo caminho correto)
$env:PATH += ";C:\Program Files\Git\bin"
```

### Opção 3: Usar GitHub Desktop

1. **Download**: https://desktop.github.com/
2. **Instalar** GitHub Desktop
3. **Usar** o Git Bash que vem com ele

### Opção 4: Usar Chocolatey

```powershell
# Instalar Chocolatey (se não tiver)
Set-ExecutionPolicy Bypass -Scope Process -Force; [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072; iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))

# Instalar Git
choco install git
```

## ✅ Verificação Pós-Instalação

Após instalar/reconfigurar:

```powershell
# Verificar versão
git --version

# Verificar configuração
git config --list

# Verificar PATH
where git
```

## 🚀 Inicializar Repositório

Após o Git estar funcionando:

```powershell
# Opção 1: Script automático
.\init-git.bat

# Opção 2: Comandos manuais
git init
git add .
git commit -m "Initial commit: Sistema Qualitec"
git branch -M main
```

## 🔧 Configuração Inicial

```powershell
# Configurar usuário
git config --global user.name "Seu Nome"
git config --global user.email "seu.email@exemplo.com"

# Configurar editor
git config --global core.editor "code --wait"

# Verificar configuração
git config --list
```

## 🆘 Solução de Problemas

### Problema: "git não é reconhecido"
**Solução**: Reinstalar Git ou adicionar ao PATH

### Problema: "Permission denied"
**Solução**: Executar como administrador

### Problema: "SSL certificate problem"
**Solução**: 
```powershell
git config --global http.sslverify false
```

### Problema: "Authentication failed"
**Solução**: Configurar credenciais
```powershell
git config --global credential.helper manager-core
```

## 📞 Suporte

Se ainda tiver problemas:

1. **Verificar** se o Git está realmente instalado
2. **Reiniciar** o terminal/PowerShell
3. **Reiniciar** o computador
4. **Reinstalar** o Git com as opções corretas

## 🎯 Próximos Passos

1. ✅ Instalar Git corretamente
2. ✅ Verificar funcionamento
3. ✅ Configurar usuário
4. ✅ Inicializar repositório
5. ✅ Conectar a repositório remoto

---

**Sistema Qualitec** - Git configurado e funcionando!
