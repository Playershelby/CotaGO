# Validação de Documentos por Tipo - CPF/CNPJ

## 📋 Overview

A funcionalidade de validação de documentos foi atualizada para reconhecer automaticamente o tipo de documento esperado baseado no CPF ou CNPJ inserido pelo usuário durante o cadastro.

## 🎯 Comportamento

### Para Cotadores (CPF - 11 dígitos)
- **Tipo de usuário**: Cotador
- **Campo `agencia_enabled`**: `False`
- **Documentos aceitos**: 
  - ✅ RG (Registro Geral)
  - ✅ CNH (Carteira Nacional de Habilitação)

### Para Agências (CNPJ - 14 dígitos)
- **Tipo de usuário**: Agência
- **Campo `agencia_enabled`**: `True`
- **Documentos aceitos**: 
  - ✅ Certificado de MEI (Microempreendedor Individual)
  - ✅ Comprovante de CNPJ (Recibo de Inscrição, etc.)

## 🔧 Implementação Técnica

### Arquivos Modificados

#### 1. `utils/document_validator.py`
**Mudanças:**
- Adicionadas palavras-chave para detecção de CNPJ e MEI
- Funções de validação específicas:
  - `validate_mei()`: Identifica certificados de MEI
  - `validate_cnpj()`: Identifica comprovantes de CNPJ
  - `validate_rg()`: Já existia - identifica RG
  - `validate_cnh()`: Já existia - identifica CNH
- Função `validate_document()` agora aceita parâmetro `expected_document_type`
  - Se `expected_document_type='CPF'` → espera RG ou CNH
  - Se `expected_document_type='CNPJ'` → espera MEI ou CNPJ
- Função `validate_and_log_document()` atualizada para aceitar tipo esperado

**Palavras-chave adicionadas:**
```python
CNPJ_KEYWORDS = [
    'cnpj', 'mei', 'microempreendedor', 'microempreendedor individual',
    'inscrição', 'estadual', 'municipal', 'contribuinte', 'razão social',
    'certificado', 'comprovante', 'recibo', 'inscrição na prefeitura'
]

MEI_KEYWORDS = [
    'mei', 'microempreendedor individual', 'certificado de mei',
    'certificado da prefeitura', 'inscrição municipal', 'autônomo',
    'prefeitura', 'cadastro na prefeitura'
]
```

#### 2. `controllers/user_controllers.py`
**Mudanças:**
- Atualizado chamada de validação para incluir tipo esperado:
```python
validation_result = validate_and_log_document(save_path, expected_document_type=tipo_documento)
```
- Agora passa `tipo_documento` ('CPF' ou 'CNPJ') ao validador

#### 3. `views/templates/cadastro.html`
**Mudanças:**
- Adicionado elemento `documentHint` para mostrar dinamicamente qual documento é esperado:
```html
<p class="supported-formats">
    <strong id="documentHint">Carregue um documento oficial com foto</strong><br>
    Formatos suportados: JPG, JPEG, PNG, PDF, DOC
</p>
```

#### 4. `views/static/Script/Cadastro.js`
**Mudanças:**
- Adicionada função que monitora o campo de CPF/CNPJ em tempo real
- Exibe box informativo mostrando:
  - Se será Cotador ou Agência
  - Quais documentos são aceitos
- Atualiza dinamicamente a dica de documento esperado
- Validação visual com cores:
  - 🔵 Azul para CPF (Cotador)
  - 🟣 Roxo para CNPJ (Agência)
  - 🟠 Laranja para formato incompleto
  - 🔴 Vermelho para formato inválido

## 📱 Fluxo do Usuário

1. **Usuário insere CPF (11 dígitos)**
   - Sistema detecta automaticamente: "CPF"
   - Exibe: "👤 Cadastro como Cotador - Documentos: RG ou CNH"
   - Dica de upload atualiza: "📄 Envie um RG ou CNH claro e legível"

2. **Usuário insere CNPJ (14 dígitos)**
   - Sistema detecta automaticamente: "CNPJ"
   - Exibe: "🏢 Cadastro como Agência - Documentos: Certificado de MEI ou Comprovante de CNPJ"
   - Dica de upload atualiza: "📄 Envie um Certificado de MEI ou Comprovante de CNPJ claro e legível"

3. **Usuário seleciona e envia documento**
   - Sistema processa com OCR
   - Verifica se é o tipo esperado
   - Se correto: ✓ Documento validado com sucesso
   - Se incorreto: ✗ Erro com mensagem clara

## 🔍 Validação por OCR

O sistema usa Tesseract OCR para:
1. Extrair texto do documento (imagem ou PDF)
2. Procurar por palavras-chave específicas
3. Validar padrões de números (CNPJ, RG, CNH)
4. Retornar resultado e tipo identificado

### Critérios de Validação

**Para RG:**
- Mínimo 2 palavras-chave RG OU
- 1 palavra-chave RG + padrão numérico RG

**Para CNH:**
- Mínimo 2 palavras-chave CNH OU
- 1 palavra-chave CNH + padrão numérico (11 dígitos)

**Para CNPJ:**
- Mínimo 2 palavras-chave CNPJ OU
- 1 palavra-chave CNPJ + padrão numérico CNPJ (14 dígitos)

**Para MEI:**
- Mínimo 2 palavras-chave MEI OU
- 2 palavras-chave CNPJ + padrão numérico

## 📊 Exemplos de Mensagens

### ✅ Sucesso - Cotador com RG
```
✓ Documento validado como RG com sucesso!
Tipo de usuário: Cotador
agencia_enabled: False
```

### ✅ Sucesso - Agência com Certificado de MEI
```
✓ Certificado de MEI validado com sucesso!
Tipo de usuário: Agência
agencia_enabled: True
```

### ❌ Erro - CNPJ com documento RG
```
✗ Para cadastro como Agência, envie um Certificado de MEI 
  ou Comprovante de CNPJ válido
```

### ❌ Erro - CPF com documento CNPJ
```
✗ Para cadastro como Cotador, envie um RG ou CNH válido
```

## 🗄️ Estrutura do Banco de Dados

```sql
CREATE TABLE Usuario (
    id INTEGER PRIMARY KEY,
    username VARCHAR(100) NOT NULL UNIQUE,
    cpf VARCHAR(14) NOT NULL UNIQUE,
    tipo_documento VARCHAR(4) NOT NULL DEFAULT 'CPF',  -- 'CPF' ou 'CNPJ'
    data_nascimento DATE,
    email VARCHAR(120) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    nick VARCHAR(10),
    agencia_enabled BOOLEAN NOT NULL DEFAULT 0,  -- False=Cotador, True=Agência
    ...
)
```

## 🧪 Testes Recomendados

### Caso 1: Cotador com RG
- CPF: 123.456.789-09 (11 dígitos)
- Documento: Upload de RG
- Esperado: ✓ Sucesso, `agencia_enabled=False`

### Caso 2: Cotador com CNH
- CPF: 987.654.321-00 (11 dígitos)
- Documento: Upload de CNH
- Esperado: ✓ Sucesso, `agencia_enabled=False`

### Caso 3: Agência com MEI
- CNPJ: 12.345.678/0001-90 (14 dígitos)
- Documento: Upload de Certificado de MEI
- Esperado: ✓ Sucesso, `agencia_enabled=True`

### Caso 4: Agência com CNPJ
- CNPJ: 98.765.432/0001-00 (14 dígitos)
- Documento: Upload de Comprovante de CNPJ
- Esperado: ✓ Sucesso, `agencia_enabled=True`

### Caso 5: Erro - Tipo errado
- CPF: 111.222.333-44 (11 dígitos)
- Documento: Upload de CNPJ
- Esperado: ✗ Erro "Para cadastro como Cotador, envie um RG ou CNH válido"

### Caso 6: Erro - Tipo errado (inverso)
- CNPJ: 11.222.333/0001-44 (14 dígitos)
- Documento: Upload de RG
- Esperado: ✗ Erro "Para cadastro como Agência, envie um Certificado de MEI ou Comprovante de CNPJ válido"

## 🚀 Deployment

Nenhuma migração de banco de dados necessária - a coluna `tipo_documento` já foi criada anteriormente.

Para ambiente de produção:
1. Garantir que Tesseract OCR está instalado
2. Testar documentos reais de diferentes tipos
3. Ajustar sensibilidade de OCR se necessário
4. Monitorar taxa de sucesso de validação

## 📝 Notas de Implementação

- OCR pode ter dificuldades com documentos de baixa qualidade
- Recomenda-se que usuários tirem fotos bem iluminadas e claras
- Documentos esmaecidos ou digitalizados podem não ser reconhecidos
- Sempre valide manualmente casos de falha para feedback ao usuário
