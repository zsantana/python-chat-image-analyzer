import os
from dotenv import load_dotenv

# Carrega as variáveis de ambiente do arquivo .env
load_dotenv()

# Configuração da página Streamlit
PAGE_CONFIG = {
    "page_title": "Chat com LLM",
    "page_icon": "💬",
    "layout": "wide",
    "initial_sidebar_state": "expanded"
}

# Modelos LLM disponíveis
AVAILABLE_MODELS = [
    "GPT-4o-mini",
    "GPT-4o",
    "AzureGPT-4o-mini"
]

# Tipos de arquivo suportados
SUPPORTED_IMAGE_TYPES = ["jpg", "jpeg", "png", "gif", "bmp", "webp"]
SUPPORTED_DOCUMENT_TYPES = ["txt", "pdf", "docx", "csv"]

# Configurações de API carregadas do arquivo .env
API_CONFIGS = {
    "GPT-4o-mini": {
        "api_key": os.getenv("GPT_4O_MINI_API_KEY"),
        "endpoint": os.getenv("GPT_4O_MINI_ENDPOINT", "https://api.openai.com/v1/chat/completions"),
        "model": "gpt-4o-mini"
    },
    "GPT-4o": {
        "api_key": os.getenv("GPT_4O_API_KEY"),
        "endpoint": os.getenv("GPT_4O_ENDPOINT", "https://api.openai.com/v1/chat/completions"),
        "model": "gpt-4o"
    },
    "AzureGPT-4o-mini": {
        "api_key": os.getenv("AZURE_GPT_4O_MINI_API_KEY"),
        "endpoint": os.getenv("AZURE_GPT_4O_MINI_ENDPOINT"),
        "model": "gpt-4o-mini",
        "api_version": os.getenv("AZURE_GPT_4O_MINI_API_VERSION", "2024-02-15-preview")
    }
}

def validate_api_configs():
    """Valida se as configurações de API estão corretas."""
    missing_configs = []
    
    for model_name, config in API_CONFIGS.items():
        if not config.get('api_key'):
            missing_configs.append(f"{model_name}: API key não configurada")
        elif config['api_key'] in ['sua-chave-api-aqui', 'sua-chave-azure-aqui', '']:
            missing_configs.append(f"{model_name}: API key precisa ser substituída pela chave real")
        
        if model_name.startswith("Azure") and not config.get('endpoint'):
            missing_configs.append(f"{model_name}: Endpoint Azure não configurado")
    
    return missing_configs

def get_available_models():
    """Retorna apenas os modelos com configuração válida."""
    valid_models = []
    for model_name, config in API_CONFIGS.items():
        if (config.get('api_key') and 
            config['api_key'] not in ['sua-chave-api-aqui', 'sua-chave-azure-aqui', '']):
            if model_name.startswith("Azure"):
                if config.get('endpoint') and config['endpoint'] != 'https://seu-recurso.openai.azure.com/':
                    valid_models.append(model_name)
            else:
                valid_models.append(model_name)
    
    return valid_models if valid_models else AVAILABLE_MODELS  # Fallback para evitar lista vazia