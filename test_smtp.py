#!/usr/bin/env python3
import sys
import os
sys.path.insert(0, '/app')

from backend.config import settings
import smtplib
from email.mime.text import MIMEText

print("=== TESTE DE CONEXÃO SMTP ===")

print(f"SMTP Host: {settings.SMTP_HOST}")
print(f"SMTP Port: {settings.SMTP_PORT}")
print(f"SMTP User: {settings.SMTP_USER}")
print(f"SMTP Pass: {settings.SMTP_PASS[:10]}..." if settings.SMTP_PASS else "None")
print(f"SMTP TLS: {settings.SMTP_TLS}")
print(f"Email From: {settings.EMAIL_FROM}")

try:
    print("\n🔌 Testando conexão SMTP...")
    
    # Criar conexão
    server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=15)
    print("✅ Conexão SMTP estabelecida")
    
    # Iniciar TLS
    if settings.SMTP_TLS:
        server.starttls()
        print("✅ TLS iniciado")
    
    # Fazer login
    if settings.SMTP_USER and settings.SMTP_PASS:
        server.login(settings.SMTP_USER, settings.SMTP_PASS)
        print("✅ Login realizado com sucesso")
    
    # Criar email de teste
    msg = MIMEText("Teste de email do sistema Qualitec")
    msg['From'] = settings.EMAIL_FROM
    msg['To'] = "vendas2@qualitec.ind.br"
    msg['Subject'] = "Teste SMTP - Sistema Qualitec"
    
    # Enviar email
    server.sendmail(settings.EMAIL_FROM, ["vendas2@qualitec.ind.br"], msg.as_string())
    print("✅ Email de teste enviado com sucesso!")
    
    server.quit()
    print("✅ Conexão fechada")
    
except Exception as e:
    print(f"❌ Erro no teste SMTP: {e}")
    import traceback
    traceback.print_exc()
