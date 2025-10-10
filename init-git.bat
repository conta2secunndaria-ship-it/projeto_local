@echo off
echo Inicializando repositório Git...

REM Verificar se Git está instalado
git --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERRO: Git não está instalado!
    echo Por favor, instale o Git em: https://git-scm.com/download/win
    pause
    exit /b 1
)

REM Inicializar repositório Git
echo Inicializando repositório Git...
git init

REM Adicionar arquivo .gitignore
echo Adicionando .gitignore...
git add .gitignore

REM Fazer commit inicial
echo Fazendo commit inicial...
git commit -m "Initial commit: Sistema Qualitec - Geração de Propostas

- Backend Flask com autenticação JWT
- Frontend JavaScript responsivo
- Integração SendGrid para emails
- Sistema de geração de PDFs
- Docker Compose para deploy
- Banco MySQL com migrações
- Sistema de filas com Celery + Redis"

REM Configurar branch principal
echo Configurando branch principal...
git branch -M main

REM Mostrar status
echo.
echo Repositório Git criado com sucesso!
echo.
echo Status do repositório:
git status

echo.
echo Para conectar a um repositório remoto, use:
echo git remote add origin URL_DO_SEU_REPOSITORIO
echo git push -u origin main

pause
