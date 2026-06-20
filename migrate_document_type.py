"""
Script de migração para adicionar a coluna document_type na tabela UserDocument
Executar este script uma única vez para atualizar o banco de dados existente.
"""

import sqlite3
import os
from datetime import datetime

def migrate_add_document_type():
    """
    Adiciona a coluna document_type na tabela UserDocument se ela não existir
    """
    # Encontrar o banco de dados
    db_path = os.path.join(os.path.dirname(__file__), 'instance', 'user.db')
    
    if not os.path.exists(db_path):
        print("Erro: Banco de dados não encontrado em", db_path)
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Verificar se a coluna já existe
        cursor.execute("PRAGMA table_info(UserDocument)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'document_type' not in columns:
            print("Adicionando coluna 'document_type' na tabela UserDocument...")
            cursor.execute("""
                ALTER TABLE UserDocument 
                ADD COLUMN document_type VARCHAR(10) DEFAULT NULL
            """)
            conn.commit()
            print("✓ Coluna 'document_type' adicionada com sucesso!")
        else:
            print("✓ Coluna 'document_type' já existe na tabela UserDocument")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"Erro durante a migração: {e}")
        return False


if __name__ == "__main__":
    migrate_add_document_type()
