"""
Script para atualizar usuários existentes com o tipo_documento correto
baseado no comprimento do CPF/CNPJ que já existe no banco.
"""

import sqlite3
import os

def atualizar_tipo_documento_existentes():
    """
    Percorre usuários existentes e define tipo_documento baseado no CPF/CNPJ
    """
    db_path = os.path.join(os.path.dirname(__file__), 'instance', 'user.db')
    
    if not os.path.exists(db_path):
        print("Erro: Banco de dados não encontrado em", db_path)
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Buscar todos os usuários
        cursor.execute("SELECT id, cpf FROM Usuario")
        usuarios = cursor.fetchall()
        
        if not usuarios:
            print("✓ Nenhum usuário para atualizar")
            return True
        
        print(f"Atualizando {len(usuarios)} usuário(s)...")
        
        for user_id, cpf in usuarios:
            # Remove caracteres especiais
            cpf_clean = cpf.replace('.', '').replace('-', '').replace('/', '')
            
            # Determina o tipo
            if len(cpf_clean) == 11:
                tipo = 'CPF'
            elif len(cpf_clean) == 14:
                tipo = 'CNPJ'
            else:
                print(f"⚠ Usuário ID {user_id}: CPF/CNPJ com tamanho inválido ({len(cpf_clean)} dígitos)")
                continue
            
            # Atualiza
            cursor.execute(
                "UPDATE Usuario SET tipo_documento = ? WHERE id = ?",
                (tipo, user_id)
            )
            print(f"  ✓ Usuário ID {user_id}: {tipo}")
        
        conn.commit()
        conn.close()
        return True
        
    except Exception as e:
        print(f"Erro durante a atualização: {e}")
        return False


if __name__ == "__main__":
    print("Atualizando tipo_documento dos usuários existentes...")
    print("-" * 50)
    
    if atualizar_tipo_documento_existentes():
        print("-" * 50)
        print("✓ Atualização concluída com sucesso!")
        print("\nAgora você pode:")
        print("1. Reiniciar o servidor (Ctrl+C e python app.py)")
        print("2. Todos os usuários existentes terão tipo_documento definido")
        print("3. Novos cadastros funcionarão normalmente com CPF ou CNPJ")
    else:
        print("-" * 50)
        print("✗ Erro durante a atualização!")
