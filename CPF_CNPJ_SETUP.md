# Funcionalidade: CPF/CNPJ - Cotador vs Agência

## Descrição

Quando um novo usuário se cadastra, o sistema automaticamente detecta se ele é um **Cotador** ou uma **Agência** baseado no tipo de documento fornecido:

- **CPF (11 dígitos)** → Usuário é registrado como **Cotador** (`agencia_enabled = False`)
- **CNPJ (14 dígitos)** → Usuário é registrado como **Agência** (`agencia_enabled = True`)

## Mudanças Implementadas

### 1. Modelo de Dados (`models/user.py`)

**Campo alterado:**
```python
cpf = db.Column(db.String(14), unique=True, nullable=False)  # CPF ou CNPJ
```

**Novo campo adicionado:**
```python
tipo_documento = db.Column(db.String(4), nullable=False, default='CPF')  # CPF ou CNPJ
```

O campo `agencia_enabled` agora funciona como indicador de tipo de usuário:
- `False` = Cotador (cadastrado com CPF)
- `True` = Agência (cadastrado com CNPJ)

### 2. Formulário de Cadastro (`views/templates/cadastro.html`)

O campo agora aceita ambos os formatos:
```html
<input id="cpf" type="text" name="cpfForm" 
    placeholder="Digite seu CPF ou CNPJ" maxlength="18" 
    title="Digite um CPF (xxx.xxx.xxx-xx) ou CNPJ (xx.xxx.xxx/xxxx-xx)">
```

### 3. Função de Registro (`controllers/user_controllers.py`)

A função `register()` agora:
1. Remove caracteres especiais do CPF/CNPJ
2. Detecta automaticamente o tipo baseado no comprimento
3. Valida o tipo de documento
4. Define `agencia_enabled` automaticamente
5. Armazena o tipo de documento no novo campo `tipo_documento`

**Exemplo de lógica:**
```python
if len(cpf_cnpj_clean) == 11:
    tipo_documento = 'CPF'
    agencia_enabled = False  # Cotador
elif len(cpf_cnpj_clean) == 14:
    tipo_documento = 'CNPJ'
    agencia_enabled = True   # Agência
```

## Como Usar

### Executar a Migração

```bash
python migrate_cpf_cnpj.py
```

Este script:
- Adiciona a coluna `tipo_documento` à tabela `Usuario`
- Mantém compatibilidade com dados existentes

### Exemplos de Cadastro

**Cotador (CPF):**
- Insere: `123.456.789-10` ou `12345678910`
- Sistema detecta como CPF
- `agencia_enabled = False`

**Agência (CNPJ):**
- Insere: `12.345.678/0001-90` ou `12345678000190`
- Sistema detecta como CNPJ
- `agencia_enabled = True`

### Acessar o Tipo do Usuário

No código, você pode verificar:
```python
if current_user.agencia_enabled:
    # É uma Agência
    print("Modo Agência Habilitado")
else:
    # É um Cotador
    print("Modo Cotador")

# Ou verificar diretamente:
print(current_user.tipo_documento)  # 'CPF' ou 'CNPJ'
```

## Validações

- CPF deve ter exatamente **11 dígitos**
- CNPJ deve ter exatamente **14 dígitos**
- O sistema remove automaticamente caracteres especiais (`.`, `-`, `/`)
- Validação de duplicação considera o documento limpo

## Mensagens de Erro

| Erro | Causa |
|------|-------|
| "CPF deve ter 11 dígitos ou CNPJ deve ter 14 dígitos" | Documento com tamanho inválido |
| "CPF já registrado" / "CNPJ já registrado" | Documento já existe no banco |

## Flash Messages

Após cadastro bem-sucedido:
- **Cotador**: "Cadastro realizado com sucesso como Cotador! HH:MM:SS"
- **Agência**: "Cadastro realizado com sucesso como Agência! HH:MM:SS"

## Notas Técnicas

- SQLite aceita strings maiores que o VARCHAR declarado, então a migração é segura
- O campo `cpf` continua sendo a chave primária única para garantir integridade
- Usuários existentes mantêm o status anterior a menos que haja re-cadastro
- O novo campo `tipo_documento` facilita filtros e relatórios futuros

## Próximos Passos (Sugestões)

1. Adicionar um script de migração para usuários existentes
2. Atualizar o dashboard para mostrar o tipo de usuário
3. Implementar regras diferentes de negócio para Cotadores vs Agências
4. Adicionar filtro no admin para ver Cotadores e Agências separadamente
5. Enviar emails customizados para cada tipo de usuário
