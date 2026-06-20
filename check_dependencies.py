"""
Verificador de dependências do sistema para validação de documentos
Valida se o Tesseract OCR está instalado e configurado corretamente
"""

import subprocess
import sys
import os
import pytesseract


def check_tesseract_installed():
    """
    Verifica se o Tesseract OCR está instalado no sistema
    
    Returns:
        Tupla: (está_instalado, caminho_tesseract, mensagem)
    """
    
    # Tentar caminhos padrão conhecidos
    possible_paths = [
        r'C:\Program Files\Tesseract-OCR\tesseract.exe',  # Windows padrão
        r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',  # Windows 32-bit
        '/usr/bin/tesseract',  # Linux
        '/usr/local/bin/tesseract',  # Linux alternativo
        '/opt/homebrew/bin/tesseract',  # macOS M1/M2
        '/usr/local/opt/tesseract/bin/tesseract',  # macOS Intel
    ]
    
    # Primeiro, tenta usar pytesseract normalmente
    try:
        version = subprocess.check_output(['tesseract', '--version'], 
                                         stderr=subprocess.STDOUT,
                                         text=True)
        return True, 'tesseract', f"✓ Tesseract encontrado no PATH: {version.split()[1]}"
    except (FileNotFoundError, subprocess.CalledProcessError):
        pass
    
    # Tenta os caminhos conhecidos
    for path in possible_paths:
        if os.path.exists(path):
            try:
                version = subprocess.check_output([path, '--version'],
                                                 stderr=subprocess.STDOUT,
                                                 text=True)
                pytesseract.pytesseract.tesseract_cmd = path
                return True, path, f"✓ Tesseract encontrado em: {path}"
            except Exception as e:
                continue
    
    return False, None, "✗ Tesseract OCR não foi encontrado no sistema"


def configure_tesseract():
    """
    Configura automaticamente o caminho do Tesseract se encontrado
    
    Returns:
        bool: True se configurado com sucesso
    """
    is_installed, path, message = check_tesseract_installed()
    
    if is_installed:
        if path != 'tesseract':
            pytesseract.pytesseract.tesseract_cmd = path
        print(f"✓ Tesseract OCR configurado: {message}")
        return True
    else:
        print(f"\n⚠️  AVISO: {message}")
        print("\n📥 Guia de Instalação:")
        print("  1. Windows: Baixe em https://github.com/UB-Mannheim/tesseract/wiki")
        print("  2. Linux:   sudo apt-get install tesseract-ocr")
        print("  3. macOS:   brew install tesseract")
        print("\n💡 Veja o arquivo TESSERACT_INSTALL_GUIDE.md para instruções detalhadas\n")
        return False


def check_ocr_dependencies():
    """
    Verifica todas as dependências necessárias para OCR
    
    Returns:
        dict: Resultado da verificação de cada dependência
    """
    dependencies = {
        'pytesseract': False,
        'PIL': False,
        'cv2': False,
        'pdf2image': False,
        'tesseract_system': False
    }
    
    # Verificar pytesseract
    try:
        import pytesseract
        dependencies['pytesseract'] = True
    except ImportError:
        pass
    
    # Verificar Pillow
    try:
        from PIL import Image
        dependencies['PIL'] = True
    except ImportError:
        pass
    
    # Verificar OpenCV
    try:
        import cv2
        dependencies['cv2'] = True
    except ImportError:
        pass
    
    # Verificar pdf2image
    try:
        from pdf2image import convert_from_path
        dependencies['pdf2image'] = True
    except ImportError:
        pass
    
    # Verificar Tesseract sistema
    is_installed, _, _ = check_tesseract_installed()
    dependencies['tesseract_system'] = is_installed
    
    return dependencies


def print_dependency_report():
    """Imprime um relatório das dependências"""
    print("\n" + "="*60)
    print("📋 VERIFICAÇÃO DE DEPENDÊNCIAS")
    print("="*60 + "\n")
    
    deps = check_ocr_dependencies()
    
    emoji_check = "✓"
    emoji_cross = "✗"
    
    for dep, installed in deps.items():
        status = emoji_check if installed else emoji_cross
        print(f"{status} {dep:<20} {'INSTALADO' if installed else 'AUSENTE'}")
    
    print("\n" + "="*60)
    
    # Verificação final
    all_installed = all(deps.values())
    
    if all_installed:
        print("✓ TODAS AS DEPENDÊNCIAS ESTÃO INSTALADAS!")
        print("  Validação de RG/CNH está pronta para usar.")
    else:
        print("⚠️  ALGUMAS DEPENDÊNCIAS ESTÃO AUSENTES")
        print("  Execute: pip install -r requirements.txt")
        if not deps['tesseract_system']:
            print("  E instale o Tesseract OCR (veja TESSERACT_INSTALL_GUIDE.md)")
    
    print("="*60 + "\n")
    
    return all_installed


if __name__ == "__main__":
    # Se executado diretamente, mostra o relatório
    print_dependency_report()
