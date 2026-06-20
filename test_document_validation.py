"""
Script de teste para validação de documentos RG/CNH
Teste local sua validação de documentos antes de usá-la em produção
"""

import sys
import os
from pathlib import Path

# Adicionar o diretório raiz ao path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.document_validator import validate_and_log_document, validate_document


def test_document(file_path):
    """
    Testa a validação de um arquivo de documento
    
    Args:
        file_path: Caminho para o arquivo a testar
    """
    print(f"\n{'='*60}")
    print(f"Testando: {file_path}")
    print(f"{'='*60}")
    
    if not os.path.exists(file_path):
        print(f"❌ Erro: Arquivo não encontrado: {file_path}")
        return
    
    # Teste 1: Validação básica
    print("\n📋 Resultado da Validação:")
    resultado = validate_and_log_document(file_path)
    
    for key, value in resultado.items():
        if key == 'details':
            print(f"  {key}:")
            for detail_key, detail_value in value.items():
                if detail_key == 'texto_extraído':
                    # Truncar texto longo
                    text_preview = detail_value[:100].replace('\n', ' ') + "..."
                    print(f"    - {detail_key}: {text_preview}")
                else:
                    print(f"    - {detail_key}: {detail_value}")
        else:
            print(f"  {key}: {value}")
    
    # Resumo
    print("\n" + "="*60)
    if resultado['valid']:
        print(f"✅ SUCESSO: Documento validado como {resultado['document_type']}")
    else:
        print(f"❌ FALHA: {resultado['message']}")
    print("="*60)


def batch_test(directory):
    """
    Testa todos os arquivos de uma diretório
    
    Args:
        directory: Diretório contendo os arquivos a testar
    """
    if not os.path.isdir(directory):
        print(f"❌ Erro: Diretório não encontrado: {directory}")
        return
    
    files = Path(directory).glob('*')
    valid_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.pdf', '.bmp'}
    
    test_files = [f for f in files if f.suffix.lower() in valid_extensions]
    
    if not test_files:
        print(f"⚠️  Nenhum arquivo de imagem/PDF encontrado em: {directory}")
        return
    
    results = {'rg': 0, 'cnh': 0, 'invalid': 0, 'error': 0}
    
    print(f"\n🔍 Testando {len(test_files)} arquivo(s) do diretório: {directory}")
    
    for file_path in test_files:
        resultado = validate_and_log_document(str(file_path))
        doc_type = resultado['document_type']
        
        if doc_type == 'RG':
            results['rg'] += 1
            print(f"  ✓ {file_path.name}: RG")
        elif doc_type == 'CNH':
            results['cnh'] += 1
            print(f"  ✓ {file_path.name}: CNH")
        elif doc_type == 'INVÁLIDO':
            results['invalid'] += 1
            print(f"  ✗ {file_path.name}: INVÁLIDO")
        else:
            results['error'] += 1
            print(f"  ⚠ {file_path.name}: ERRO ({resultado['message']})")
    
    print(f"\n{'='*60}")
    print("📊 RESUMO DOS TESTES:")
    print(f"  RGs válidos: {results['rg']}")
    print(f"  CNHs válidas: {results['cnh']}")
    print(f"  Documentos inválidos: {results['invalid']}")
    print(f"  Erros ao processar: {results['error']}")
    print(f"{'='*60}\n")


def main():
    """Função principal do script de teste"""
    print("\n🧪 TESTE DE VALIDAÇÃO DE DOCUMENTOS (RG/CNH)")
    print("=" * 60)
    
    if len(sys.argv) > 1:
        path = sys.argv[1]
        
        if os.path.isdir(path):
            batch_test(path)
        elif os.path.isfile(path):
            test_document(path)
        else:
            print(f"❌ Erro: Caminho inválido: {path}")
    else:
        print("\n📖 USO:")
        print("  python test_document_validation.py <arquivo_ou_diretorio>")
        print("\n📝 EXEMPLOS:")
        print("  python test_document_validation.py documento.jpg")
        print("  python test_document_validation.py ./documentos/")
        print("  python test_document_validation.py ./user_documents/")
        print("\n💡 DICAS:")
        print("  - Use imagens claras e bem iluminadas")
        print("  - O documento deve estar completamente visível")
        print("  - Formatos suportados: JPG, PNG, GIF, PDF")


if __name__ == "__main__":
    main()
