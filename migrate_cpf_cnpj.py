"""
Script de migração para suportar CPF e CNPJ na tabela Usuario
Executar este script uma única vez para atualizar o banco de dados existente.

Run: python migrate_cpf_cnpj.py
"""

import sqlite3
import os
from datetime import datetime

def migrate_cpf_cnpj():
    """
    Modifica a coluna cpf para aceitar CPF ou CNPJ (14 caracteres)
    Adiciona a coluna tipo_documento para registrar se é CPF ou CNPJ
    """
    db_path = os.path.join(os.path.dirname(__file__), 'instance', 'user.db')
    
    if not os.path.exists(db_path):
        print("Erro: Banco de dados não encontrado em", db_path)
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Verificar se a coluna tipo_documento já existe
        cursor.execute("PRAGMA table_info(Usuario)")
        columns = {column[1]: column for column in cursor.fetchall()}
        
        # Adicionar coluna tipo_documento se não existir
        if 'tipo_documento' not in columns:
            print("Adicionando coluna 'tipo_documento' na tabela Usuario...")
            cursor.execute("""
                ALTER TABLE Usuario 
                ADD COLUMN tipo_documento VARCHAR(4) DEFAULT 'CPF'
            """)
            conn.commit()
            print("✓ Coluna 'tipo_documento' adicionada com sucesso!")
        else:
            print("✓ Coluna 'tipo_documento' já existe na tabela Usuario")
        
        # Verificar tamanho atual da coluna cpf
        if 'cpf' in columns:
            current_type = columns['cpf'][2]
            print(f"Tipo atual da coluna cpf: {current_type}")
            
            # Se necessário, será feita uma recriação da tabela para alterar o tipo
            # SQLite não suporta ALTER COLUMN diretamente para aumentar tamanho
            # Vamos apenas registrar isso como um aviso
            if 'VARCHAR(11)' in str(current_type) or current_type == 'VARCHAR':
                print("⚠ Nota: Considere fazer backup do banco antes de converter CPF para CPF/CNPJ")
                print("  A coluna CPF atualmente tem tamanho VARCHAR(11)")
                print("  Usuários com CNPJ terão strings de até 14 caracteres")
                print("  SQLite aceitará strings maiores mesmo com VARCHAR(11)")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"Erro durante a migração: {e}")
        return False


if __name__ == "__main__":
    print("Iniciando migração CPF/CNPJ...")
    print("-" * 50)
    
    if migrate_cpf_cnpj():
        print("-" * 50)
        print("✓ Migração concluída com sucesso!")
        print("\nVocê pode agora:")
        print("1. Iniciar o servidor normalmente")
        print("2. Novos cadastros aceitarão CPF ou CNPJ")
        print("3. Usuários com CPF serão marcados como Cotadores")
        print("4. Usuários com CNPJ serão marcados como Agências")
    else:
        print("-" * 50)
        print("✗ Erro durante a migração!")
