"""
Módulo para validação de documentos (RG e CNH) usando OCR
"""
import os
import cv2
import numpy as np
from typing import Tuple, Dict, List
import pytesseract
from PIL import Image
import re


# Palavras-chave para identificar RG
RG_KEYWORDS = [
    'registro geral',
    'registro estadual',
    'rg',
    'identidade',
    'estado',
    'cartório',
    'filiação',
    'naturalidade'
]

# Palavras-chave para identificar CNH
CNH_KEYWORDS = [
    'carteira nacional',
    'habilitação',
    'cnh',
    'categorias',
    'categoria',
    'validade',
    'permissão',
    'motorista',
    'assinatura do',
    'condutor',
    'data da primeira'
]

# Palavras-chave para identificar CNPJ/Certificado de MEI
CNPJ_KEYWORDS = [
    'cnpj',
    'cadastro nacional da pessoa jurídica',
    'comprovante de inscrição e de situação cadastral',
    'inscrição e de situação cadastral',
    'república federativa do brasil',
    'número de inscrição',
    'nome empresarial',
    'título do estabelecimento',
    'código e descrição da atividade econômica principal',
    'código e descrição da natureza jurídica',
    'situação cadastral',
    'data da situação cadastral',
    'receita federal',
    'mei',
    'microempreendedor',
    'microempreendedor individual',
    'inscrição',
    'estadual',
    'municipal',
    'contribuinte',
    'razão social',
    'certificado',
    'comprovante',
    'recibo',
    'inscrição na prefeitura'
]

MEI_KEYWORDS = [
    'mei',
    'microempreendedor individual',
    'certificado de mei',
    'certificado da prefeitura',
    'inscrição municipal',
    'autônomo',
    'prefeitura',
    'cadastro na prefeitura'
]

# Padrões específicos
RG_PATTERN = r'\d{1,3}\.\d{3,4}\.\d{3}\-\d{1}|\d{1,2}\.\d{3,4}\.\d{3,4}\.\d{1}'  # Padrão RG
CNH_PATTERN = r'\d{11}|\d{9}\d{2}'  # Padrão CNH (11 dígitos)
CNPJ_PATTERN = r'\d{2}\.\d{3}\.\d{3}/\d{4}\-\d{2}|\d{14}'  # Padrão CNPJ
MEI_PATTERN = r'\d{2}\.\d{3}\.\d{3}/\d{4}\-\d{2}|\d{14}'  # Padrão MEI (mesmo do CNPJ)


def extract_text_from_image(image_path: str) -> str:
    """
    Extrai texto de uma imagem usando Tesseract OCR com múltiplas tentativas.
    """
    try:
        img = cv2.imread(image_path)
        if img is None:
            return ""

        # Converte para RGB para compatibilidade com PIL/Tesseract
        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

        candidates = []

        # Original
        candidates.append(rgb)

        # Escala de cinza + threshold adaptativo
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        th_adapt = cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 31, 15
        )
        candidates.append(cv2.cvtColor(th_adapt, cv2.COLOR_GRAY2RGB))

        # Otsu
        _, th_otsu = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        candidates.append(cv2.cvtColor(th_otsu, cv2.COLOR_GRAY2RGB))

        # Upscale para melhorar OCR em texto pequeno
        h, w = gray.shape[:2]
        scale = 2 if max(h, w) < 2500 else 1
        if scale > 1:
            up = cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
            candidates.append(cv2.cvtColor(up, cv2.COLOR_GRAY2RGB))

        configs = [
            '--oem 3 --psm 6',
            '--oem 3 --psm 4',
            '--oem 3 --psm 11'
        ]

        best_text = ""
        best_score = 0

        for cand in candidates:
            pil_img = Image.fromarray(cand)
            for cfg in configs:
                try:
                    text = pytesseract.image_to_string(pil_img, lang='por+eng', config=cfg) or ""
                except Exception:
                    text = ""
                t = text.lower()
                score = len(t.strip())
                if score > best_score:
                    best_score = score
                    best_text = t

        return best_text
    except Exception as e:
        print(f"Erro ao extrair texto com Tesseract: {e}")
        return ""


def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extrai texto de um PDF.

    Estratégia:
    1) Tenta extrair texto nativo do PDF (quando existe camada de texto);
    2) Se falhar/ficar vazio, faz OCR por imagem (pdf2image + tesseract).
    """
    # 1) Extração de texto nativo (mais confiável para PDFs legíveis)
    native_text = ""
    try:
        from pypdf import PdfReader
        reader = PdfReader(pdf_path)
        parts = []
        for page in reader.pages:
            page_text = page.extract_text() or ""
            if page_text.strip():
                parts.append(page_text)
        native_text = "\n".join(parts).strip().lower()
    except Exception as e:
        print(f"Aviso: falha ao extrair texto nativo do PDF: {e}")

    if native_text:
        return native_text

    # 2) Fallback para OCR
    try:
        from pdf2image import convert_from_path
        import pytesseract

        images = convert_from_path(pdf_path)
        full_text = ""

        for image in images:
            text = pytesseract.image_to_string(image, lang='por')
            full_text += (text or "").lower() + "\n"

        return full_text.strip()
    except Exception as e:
        print(f"Erro ao extrair texto do PDF por OCR: {e}")
        return ""


def preprocess_image(image_path: str) -> str:
    """
    Pré-processa a imagem para melhorar a qualidade do OCR
    
    Args:
        image_path: Caminho para o arquivo de imagem
        
    Returns:
        Texto extraído após pré-processamento
    """
    try:
        img = cv2.imread(image_path)
        if img is None:
            return ""
        
        # Converter para escala de cinza
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Aplicar threshold
        _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
        
        # Redimensionar se necessário
        if img.shape[0] < 300 or img.shape[1] < 300:
            scale = max(300 / img.shape[0], 300 / img.shape[1])
            thresh = cv2.resize(thresh, None, fx=scale, fy=scale)
        
        # Converter de volta para PIL Image
        pil_img = Image.fromarray(thresh)
        text = pytesseract.image_to_string(pil_img, lang='por')
        
        return text.lower()
    except Exception as e:
        print(f"Erro ao pré-processar imagem: {e}")
        return ""


def validate_rg(text: str) -> bool:
    """
    Valida se o texto contém características de um RG
    
    Args:
        text: Texto extraído do documento
        
    Returns:
        True se o documento aparenta ser um RG
    """
    if not text:
        return False
    
    # Verificar palavras-chave
    keyword_match = sum(1 for keyword in RG_KEYWORDS if keyword in text)
    
    # Verificar padrão de números do RG
    rg_match = re.search(RG_PATTERN, text)
    
    # Precisa ter pelo menos 2 palavras-chave ou o padrão de RG
    return keyword_match >= 2 or (rg_match is not None and keyword_match >= 1)


def validate_cnh(text: str) -> bool:
    """
    Valida se o texto contém características de uma CNH
    
    Args:
        text: Texto extraído do documento
        
    Returns:
        True se o documento aparenta ser uma CNH
    """
    if not text:
        return False
    
    # Verificar palavras-chave
    keyword_match = sum(1 for keyword in CNH_KEYWORDS if keyword in text)
    
    # Verificar padrão de números (11 dígitos)
    cnh_match = re.search(r'\d{11}', text)
    
    # Precisa ter pelo menos 2 palavras-chave ou número com 11 dígitos
    return keyword_match >= 2 or (cnh_match is not None and keyword_match >= 1)


def validate_cnpj(text: str) -> bool:
    """
    Valida se o texto contém características de um CNPJ/Comprovante de CNPJ
    """
    if not text:
        return False

    normalized = " ".join(text.lower().split())

    # Remove caracteres não numéricos para detectar CNPJ contínuo
    only_digits = re.sub(r'\D', '', normalized)

    # Palavras-chave (contagem)
    keyword_match = sum(1 for keyword in CNPJ_KEYWORDS if keyword in normalized)

    # Padrões de CNPJ (formatado ou 14 dígitos)
    cnpj_match = re.search(CNPJ_PATTERN, normalized) or re.search(r'\d{14}', only_digits)

    # Frases fortes típicas do comprovante da RFB
    strong_markers = [
        'cadastro nacional da pessoa jurídica',
        'comprovante de inscrição e de situação cadastral',
        'receita federal',
        'república federativa do brasil',
        'situação cadastral',
        'nome empresarial'
    ]
    strong_match = sum(1 for m in strong_markers if m in normalized)

    # Regras:
    # 1) Achou CNPJ + ao menos 1 marcador textual;
    # 2) ou 2+ marcadores fortes;
    # 3) ou muitas keywords genéricas de CNPJ.
    return (
        (cnpj_match is not None and (keyword_match >= 1 or strong_match >= 1))
        or strong_match >= 2
        or keyword_match >= 3
    )


def validate_mei(text: str) -> bool:
    """
    Valida se o texto contém características de um Certificado de MEI
    
    Args:
        text: Texto extraído do documento
        
    Returns:
        True se o documento aparenta ser um certificado de MEI
    """
    if not text:
        return False
    
    # Verificar palavras-chave específicas de MEI
    keyword_match = sum(1 for keyword in MEI_KEYWORDS if keyword in text)
    
    # Verificar palavras-chave genéricas de CNPJ também
    cnpj_keyword_match = sum(1 for keyword in CNPJ_KEYWORDS if keyword in text)
    
    # Padrão de CNPJ
    mei_pattern_match = re.search(CNPJ_PATTERN, text)
    
    # MEI precisa ter pelo menos 2 palavras-chave específicas OU 2 palavras-chave genéricas + padrão
    return keyword_match >= 2 or (cnpj_keyword_match >= 2 and mei_pattern_match is not None)


def validate_document(file_path: str, expected_document_type: str = None) -> Tuple[bool, str, Dict]:
    """
    Valida se o documento é um documento válido
    
    Args:
        file_path: Caminho para o arquivo do documento
        expected_document_type: Tipo esperado ('CPF', 'CNPJ', 'RG', 'CNH', None para qualquer um)
        
    Returns:
        Tupla contendo (é_válido, tipo_documento, detalhes_adicionais)
        - é_válido: True se for um documento válido
        - tipo_documento: "RG", "CNH", "CNPJ", "MEI", "INVÁLIDO" ou "ERRO"
        - detalhes_adicionais: Dicionário com informações adicionais
    """
    
    if not os.path.exists(file_path):
        return False, "ERRO", {"mensagem": "Arquivo não encontrado"}
    
    # Obtém extensão do arquivo
    _, ext = os.path.splitext(file_path)
    ext = ext.lower()
    
    # Extrai texto baseado no tipo de arquivo
    if ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp']:
        text = extract_text_from_image(file_path)
        if not text:
            # Tenta com pré-processamento
            text = preprocess_image(file_path)
    elif ext == '.pdf':
        text = extract_text_from_pdf(file_path)
    else:
        return False, "ERRO", {"mensagem": "Formato de arquivo não suportado"}
    
    if not text:
        return False, "ERRO", {
            "mensagem": "Não foi possível extrair texto do documento. Certifique-se de que a imagem está clara e legível."
        }
    
    # Valida o tipo de documento
    is_rg = validate_rg(text)
    is_cnh = validate_cnh(text)
    is_cnpj = validate_cnpj(text)
    is_mei = validate_mei(text)
    
    details = {
        "texto_extraído": text[:200],  # Primeiros 200 caracteres
        "comprimento_texto": len(text)
    }
    
    # Se esperamos um tipo específico de documento
    if expected_document_type:
        if expected_document_type.upper() == 'CPF':
            # CPF espera RG ou CNH
            if is_rg:
                return True, "RG", details
            elif is_cnh:
                return True, "CNH", details
            else:
                return False, "INVÁLIDO", {
                    **details,
                    "mensagem": "Para cadastro como Cotador, envie um RG ou CNH válido"
                }
        elif expected_document_type.upper() == 'CNPJ':
            # CNPJ espera MEI ou CNPJ
            if is_mei:
                return True, "MEI", details
            elif is_cnpj:
                return True, "CNPJ", details
            else:
                return False, "INVÁLIDO", {
                    **details,
                    "mensagem": "Para cadastro como Agência, envie um Certificado de MEI ou Comprovante de CNPJ válido"
                }
    
    # Se não especifica tipo, aceita qualquer um
    if is_rg:
        return True, "RG", details
    elif is_cnh:
        return True, "CNH", details
    elif is_mei:
        return True, "MEI", details
    elif is_cnpj:
        return True, "CNPJ", details
    else:
        return False, "INVÁLIDO", {
            **details,
            "mensagem": "O documento não parece ser um RG, CNH, MEI ou CNPJ válido"
        }


def validate_and_log_document(file_path: str, expected_document_type: str = None) -> Dict:
    """
    Valida documento e retorna um dicionário com resultado e mensagem para o usuário
    
    Args:
        file_path: Caminho para o arquivo do documento
        expected_document_type: Tipo esperado ('CPF', 'CNPJ', 'RG', 'CNH', None para qualquer um)
        
    Returns:
        Dicionário com chaves: 'valid', 'message', 'document_type'
    """
    is_valid, doc_type, details = validate_document(file_path, expected_document_type)
    
    result = {
        "valid": is_valid,
        "document_type": doc_type,
        "details": details
    }
    
    # Mensagens amigáveis
    messages = {
        "RG": "✓ Documento validado como RG com sucesso!",
        "CNH": "✓ Documento validado como CNH com sucesso!",
        "CNPJ": "✓ Comprovante de CNPJ validado com sucesso!",
        "MEI": "✓ Certificado de MEI validado com sucesso!",
        "INVÁLIDO": "✗ O documento enviado não é válido",
        "ERRO": f"✗ Erro ao processar o documento: {details.get('mensagem', 'Erro desconhecido')}. Tente novamente com uma imagem de melhor qualidade."
    }
    
    # Se há mensagem customizada nos detalhes, usa ela
    if "mensagem" in details:
        result["message"] = details["mensagem"]
    else:
        result["message"] = messages.get(doc_type, "Erro ao validar documento")
    
    return result
