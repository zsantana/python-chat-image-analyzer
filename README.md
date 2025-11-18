Aplicação de chat interativa com suporte a múltiplos modelos LLM e upload de arquivos.

## 📋 Funcionalidades

- ✅ Interface de chat estilo ChatGPT
- ✅ Histórico completo de conversas
- ✅ Seleção de modelos LLM (GPT-4.1-mini, GPT-4.5-1-mini, AzureGPT-4.1-mini)
- ✅ Upload e processamento de imagens (com conversão automática para base64)
- ✅ Upload de documentos de texto
- ✅ Contexto de conversa com arquivos anexados
- ✅ Exportação de conversas
- ✅ Interface limpa e responsiva

## 🏗️ Estrutura do Projeto

```
project/
│
├── app.py                  # Aplicação principal
├── config.py              # Configurações e constantes
├── chat_manager.py        # Gerenciamento do histórico de chat
├── file_handler.py        # Processamento de arquivos
├── llm_service.py         # Serviço de comunicação com LLMs
├── ui_components.py       # Componentes da interface
├── requirements.txt       # Dependências do projeto
└── README.md             # Este arquivo
```

## 🚀 Como Executar

### 1. Instalar Dependências

```bash
pip install -r requirements.txt
```

### 2. Configurar Variáveis de Ambiente

1. Copie o arquivo de exemplo:
```bash
cp .env.example .env
```

2. Edite o arquivo `.env` e adicione suas chaves de API reais:

```bash
# OpenAI GPT-4.1-mini
GPT_4_1_MINI_API_KEY=sua-chave-openai-aqui
GPT_4_1_MINI_ENDPOINT=https://api.openai.com/v1/chat/completions

# OpenAI GPT-4.5-1-mini
GPT_4_5_1_MINI_API_KEY=sua-chave-openai-aqui
GPT_4_5_1_MINI_ENDPOINT=https://api.openai.com/v1/chat/completions

# Azure OpenAI GPT-4.1-mini
AZURE_GPT_4_1_MINI_API_KEY=sua-chave-azure-aqui
AZURE_GPT_4_1_MINI_ENDPOINT=https://seu-recurso.openai.azure.com/
AZURE_GPT_4_1_MINI_API_VERSION=2024-02-15-preview
```

⚠️ **Importante**: Nunca commite o arquivo `.env` com suas chaves reais. O arquivo já está incluído no `.gitignore`.

### 3. Executar a Aplicação

```bash
streamlit run app.py
```

A aplicação abrirá automaticamente no navegador em `http://localhost:8501`

## 📦 Arquivos Suportados

### Imagens
- JPG, JPEG, PNG, GIF, BMP, WEBP
- Conversão automática para base64
- Redimensionamento automático (máximo 2000px)

### Documentos
- TXT, PDF, DOCX, CSV
- Limite de 10.000 caracteres por documento

## 🔧 Personalização

### Adicionar Novo Modelo

1. Adicione o modelo em `config.py`:
```python
AVAILABLE_MODELS = [
    "GPT-4.1-mini",
    "GPT-4.5-1-mini",
    "AzureGPT-4.1-mini",
    "Seu-Novo-Modelo"  # Adicione aqui
]
```

2. Configure as credenciais em `API_CONFIGS`

### Integração Real com API

O código atual usa uma resposta simulada. Para integrar com uma API real:

1. Abra `llm_service.py`
2. Descomente e adapte o método `_call_openai_api()`
3. Modifique o método `send_message()` para usar a chamada real

## 🎨 Responsabilidades dos Módulos

- **app.py**: Ponto de entrada, inicialização do Streamlit
- **config.py**: Configurações centralizadas
- **chat_manager.py**: Gerencia histórico e contexto de mensagens
- **file_handler.py**: Processa e converte arquivos
- **llm_service.py**: Comunica-se com APIs de LLM
- **ui_components.py**: Renderiza interface e gerencia interações

## 🔒 Segurança

⚠️ **IMPORTANTE**: Nunca commite suas chaves de API no repositório!

- Use variáveis de ambiente para chaves sensíveis
- Adicione `config.py` ao `.gitignore` se contiver credenciais
- Considere usar `streamlit secrets` para produção

## 📝 Licença

Projeto de código aberto para fins educacionais.