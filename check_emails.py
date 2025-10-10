#!/usr/bin/env python3
import sys
import os
sys.path.insert(0, '/app')

from backend.database import get_db_cursor

print("=== VERIFICAÇÃO DA FILA DE EMAILS ===")

try:
    with get_db_cursor() as (conn, cur):
        # Verificar emails na fila
        cur.execute("""
            SELECT id, to_email, status, last_error, attempts, max_attempts, created_at 
            FROM email_queue 
            ORDER BY created_at DESC 
            LIMIT 5
        """)
        rows = cur.fetchall()
        
        print(f"\n📧 Últimos {len(rows)} emails na fila:")
        for row in rows:
            print(f"  ID: {row['id']}")
            print(f"  Para: {row['to_email']}")
            print(f"  Status: {row['status']}")
            print(f"  Tentativas: {row['attempts']}/{row['max_attempts']}")
            print(f"  Erro: {row['last_error'] or 'Nenhum'}")
            print(f"  Criado: {row['created_at']}")
            print("  ---")
        
        # Estatísticas gerais
        cur.execute("""
            SELECT status, COUNT(*) as count 
            FROM email_queue 
            GROUP BY status
        """)
        stats = cur.fetchall()
        
        print(f"\n📊 Estatísticas da fila:")
        for stat in stats:
            print(f"  {stat['status']}: {stat['count']} emails")
            
except Exception as e:
    print(f"❌ Erro ao verificar fila: {e}")
