# Validação de Documentos (RG/CNH) - CotaGO

## Descrição

A aplicação agora valida automaticamente se o arquivo enviado durante o registro de um usuário é um RG (Registro Geral) ou CNH (Carteira Nacional de Habilitação).

## Funcionamento

O sistema utiliza **OCR (Optical Character Recognition)** para:
1. Extrair texto da imagem/PDF do documento
2. Analisar palavras-chave específicas de RG ou CNH
3. Validar padrões numéricos dos documentos
4. Retornar mensagens de erro ou sucesso

## Instalação

### 1. Instalar dependências Python

```bash
pip install -r requirements.txt
```

### 2. Instalar Tesseract OCR

**No Windows:**
1. Download: https://github.com/UB-Mannheim/tesseract/wiki
2. Execute o instalador (tesseract-ocr-w64-setup-v5.3.0.exe ou similar)
3. Aceite o caminho padrão de instalação: `C:\Program Files\Tesseract-OCR`

**No Linux (Ubuntu/Debian):**
```bash
sudo apt-get install tesseract-ocr
sudo apt-get install libtesseract-dev
sudo apt-get install poppler-utils
```

**No macOS:**
```bash
brew install tesseract
brew install poppler
```

### 3. Migrar o banco de dados

Se você já tem um banco de dados existente, execute:

```bash
python migrate_document_type.py
```

Este script adiciona a coluna `document_type` na tabela `UserDocument`.

## Como Funciona

### Fluxo de Validação no Registro:

1. **Usuário faz upload de arquivo** durante o cadastro
2. **Arquivo é salvo temporariamente** no servidor
3. **OCR extrai o texto** do documento
4. **Sistema valida** se é RG ou CNH:
   - Procura por palavras-chave específicas
   - Valida padrões numéricos (RG ou CNH)
5. **Resultado:**
   - ✓ Se válido → Documento é salvo e cadastro é concluído
   - ✗ Se inválido → Arquivo é deletado e erro é exibido ao usuário

### Palavras-chave Detectadas

**RG:**
- registro geral
- registro estadual
- rg
- identidade
- estado
- cartório
- filiação
- naturalidade

**CNH:**
- carteira nacional
- habilitação
- cnh
- categorias
- validade
- permissão
- motorista
- assinatura do condutor

## Mensagens de Erro

| Situação | Mensagem |
|----------|----------|
| Arquivo não é RG/CNH | "O documento não parece ser um RG ou CNH válido" |
| Imagem ilegível | "Não foi possível extrair texto do documento. Certifique-se de que a imagem está clara e legível." |
| Formato não suportado | "Tipo de arquivo não permitido. Use: jpg, jpeg, png, gif ou pdf" |
| RG válido | "✓ Documento validado como RG com sucesso!" |
| CNH válida | "✓ Documento validado como CNH com sucesso!" |

## Formatos Suportados

- ✓ JPEG
- ✓ PNG
- ✓ GIF
- ✓ PDF

## Configuração Avançada

### Variáveis de Ambiente

Se o Tesseract não estiver no caminho padrão, configure:

**Windows (no seu app.py ou .env):**
```python
import pytesseract
pytesseract.pytesseract.pytesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
```

**Linux/Mac:**
```bash
# Adicione ao seu .env ou ao código
export TESSERACT_PATH=/usr/bin/tesseract
```

### Melhorar Detecção

Se o OCR não está detectando bem, você pode:

1. **Aumentar requisitos de qualidade** no arquivo `utils/document_validator.py`:
   - Modificar `keyword_match >= 2` para `>= 3`
   - Ajustar thresholds de confiança

2. **Usar pré-processamento de imagem** que já está implementado:
   - O sistema tenta automaticamente com pré-processamento se a primeira tentativa falhar

## Estrutura do Banco de Dados

A tabela `UserDocument` agora tem:

```python
class UserDocument(db.Model):
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('Usuario.id'))
    filename = Column(String(255))
    path = Column(String(512))
    document_type = Column(String(10))  # 'RG', 'CNH', ou None
    upload_date = Column(DateTime, default=datetime.utcnow)
```

## Teste Manual

Para testar a validação sem fazer upload:

```python
from utils.document_validator import validate_and_log_document

resultado = validate_and_log_document('/caminho/para/seu/documento.jpg')
print(resultado)
# Retorna: {
#   'valid': True/False,
#   'document_type': 'RG' | 'CNH' | 'INVÁLIDO' | 'ERRO',
#   'message': 'Mensagem amigável ao usuário',
#   'details': {...}
# }
```

## Troubleshooting

### "pytesseract.TesseractNotFoundError"

**Solução:** Tesseract OCR não está instalado ou não está no PATH

```python
# No Windows, adicione isto ao seu código:
import pytesseract
pytesseract.pytesseract.pytesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
```

### "No module named 'pdf2image'"

**Solução:** Instale as dependências:

```bash
pip install pdf2image
sudo apt-get install poppler-utils  # Linux
# ou
brew install poppler  # macOS
```

### Validação não funciona com certas imagens

**Soluções:**
1. Certifique-se que a imagem está clara e bem iluminada
2. Redimensione imagens muito pequenas (< 300x300 pixels)
3. Verifique se o documento está completamente visível na foto

## Performance

- Imagens JPEG/PNG: ~1-3 segundos
- PDFs com uma página: ~2-4 segundos
- PDFs com múltiplas páginas: ~4-10 segundos                                               

Considere implementar processamento em background para não bloquear o usuário.

## Próximas Melhorias

- [ ] Validação de número do RG/CNH contra base de dados
- [ ] Detecção de documentos falsos/manipulados
- [ ] Suporte para liveness check (selfie com documento)
- [ ] Machine Learning para melhorar detecção
- [ ] Processamento assíncrono com Celery
- [ ] Cache de resultados de validação

## Licença

Este módulo é parte do projeto CotaGO.
