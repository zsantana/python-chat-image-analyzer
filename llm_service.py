import requests
import json
import logging
from typing import List, Dict
from config import API_CONFIGS

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LLMService:
    """Gerencia a comunicação com os modelos LLM."""
    
    def __init__(self, model_name: str):
        self.model_name = model_name
        self.config = API_CONFIGS.get(model_name, {})
    
    def send_message(self, messages: List[Dict[str, str]], 
                     image_data: List[Dict] = None) -> str:
        """
        Envia mensagens para o LLM e retorna a resposta.
        
        Args:
            messages: Lista de mensagens no formato [{"role": "user", "content": "..."}]
            image_data: Lista opcional de dados de imagem
            
        Returns:
            Resposta do modelo LLM
        """
        
        # Verifica se as credenciais estão configuradas
        if not self.config.get('api_key'):
            return "❌ Erro: Chave de API não configurada. Verifique o arquivo .env"
        
        # Chama a API real
        if self.model_name.startswith("Azure"):
            return self._call_azure_api(messages, image_data)
        else:
            return self._call_openai_api(messages, image_data)
    
    def _simulate_response(self, messages: List[Dict[str, str]], 
                          image_data: List[Dict] = None) -> str:
        """
        Simula uma resposta do LLM para testes.
        Substitua este método pela integração real com a API.
        """
        last_message = messages[-1]["content"] if messages else ""
        
        # Verifica se há imagens
        has_images = image_data and len(image_data) > 0
        
        response_parts = [
            f"[Simulação de resposta do {self.model_name}]\\n\\n"
        ]
        
        if has_images:
            response_parts.append(f"Recebi {len(image_data)} imagem(ns) para análise.\\n\\n")
        
        response_parts.append(f"Você disse: '{last_message[:100]}...'\\n\\n")
        response_parts.append(
            "Esta é uma resposta simulada. Para usar um modelo real, "
            "configure as credenciais da API em config.py e implemente "
            "a chamada à API no método send_message()."
        )
        
        return "".join(response_parts)
    
    def _call_openai_api(self, messages: List[Dict[str, str]], 
                         image_data: List[Dict] = None) -> str:
        """
        Implementação real com OpenAI API.
        Suporta envio de imagens em base64 no formato multimodal.
        """
        logger.info(f"🔵 Iniciando chamada OpenAI API - Modelo: {self.config['model']}")
        logger.info(f"📊 Total de mensagens: {len(messages)}")
        logger.info(f"🖼️ Total de imagens: {len(image_data) if image_data else 0}")
        
        # Validação da API key
        api_key = self.config.get('api_key', '')
        if not api_key:
            logger.error("❌ API key não encontrada na configuração!")
            return "❌ Erro: API key não configurada"
        
        logger.info(f"🔑 API Key presente: {len(api_key)} caracteres")
        logger.info(f"🔑 Início da key: {api_key[:10]}...")
        logger.info(f"🔑 Fim da key: ...{api_key[-4:]}")
        
        # Verifica se a key parece válida (formato OpenAI)
        if not api_key.startswith('sk-'):
            logger.warning("⚠️ ATENÇÃO: A API key não começa com 'sk-'. Isso pode indicar uma key inválida!")
        
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        # Prepara mensagens com imagens se houver
        formatted_messages = []
        
        # Se há imagens, usa formato multimodal para a última mensagem do usuário
        if image_data:
            logger.info("🎨 Preparando formato multimodal com imagens...")
            
            # Adiciona todas as mensagens anteriores normalmente
            for msg in messages[:-1]:
                formatted_messages.append(msg)
            
            # Formata a última mensagem do usuário com imagens
            last_msg = messages[-1]
            if last_msg["role"] == "user":
                content = []
                
                # Adiciona o texto da mensagem
                content.append({"type": "text", "text": last_msg["content"]})
                
                # Adiciona todas as imagens
                for idx, img in enumerate(image_data):
                    image_url = f"data:{img['mime_type']};base64,{img['data']}"
                    logger.info(f"📸 Imagem {idx+1}: {img['name']} ({img['mime_type']}) - {len(img['data'])} chars base64")
                    content.append({
                        "type": "image_url",
                        "image_url": {
                            "url": image_url
                        }
                    })
                
                formatted_messages.append({
                    "role": "user",
                    "content": content
                })
            else:
                formatted_messages.append(last_msg)
        else:
            # Sem imagens, usa formato padrão
            logger.info("📝 Usando formato padrão (sem imagens)")
            formatted_messages = messages
        
        payload = {
            "model": self.config["model"],
            "messages": formatted_messages,
            "max_tokens": 1000,
            "temperature": 0.7
        }
        
        # Log do payload (sem base64 completo para não poluir)
        payload_log = json.dumps(payload, indent=2, ensure_ascii=False)
        if image_data:
            # Trunca base64 no log
            payload_log = payload_log[:1000] + "... [truncado]"
        logger.info(f"📤 Payload preparado:\n{payload_log}")
        
        try:
            logger.info(f"🚀 Enviando requisição para: {self.config['endpoint']}")
            response = requests.post(
                self.config["endpoint"],
                headers=headers,
                json=payload,
                timeout=30
            )
            
            logger.info(f"📥 Resposta recebida - Status: {response.status_code}")
            
            # Log do body da resposta em caso de erro
            if response.status_code != 200:
                logger.error(f"❌ Erro HTTP {response.status_code}: {response.text}")
                
                # Mensagens específicas para erros comuns
                if response.status_code == 401:
                    logger.error("🔐 Erro 401 - Unauthorized: Verifique se a API key está correta")
                    logger.error("   1. Certifique-se que a key começa com 'sk-'")
                    logger.error("   2. Verifique se a key não expirou")
                    logger.error("   3. Confirme que a key está no arquivo .env corretamente")
                elif response.status_code == 429:
                    logger.error("⏱️ Erro 429 - Rate Limit: Muitas requisições")
                elif response.status_code == 400:
                    logger.error("📋 Erro 400 - Bad Request: Problema no formato da requisição")
            
            response.raise_for_status()
            
            result = response.json()
            logger.info("✅ Resposta processada com sucesso")
            
            # Tenta pegar output_text primeiro (para modelos que usam esse formato)
            if "output_text" in result:
                logger.info("📄 Usando campo 'output_text' da resposta")
                return result["output_text"]
            
            # Fallback para formato padrão OpenAI
            logger.info("📄 Usando campo 'choices[0].message.content' da resposta")
            return result["choices"][0]["message"]["content"]
        
        except requests.exceptions.RequestException as e:
            logger.error(f"❌ Erro de conexão: {str(e)}")
            return f"❌ Erro de conexão: {str(e)}"
        except KeyError as e:
            logger.error(f"❌ Erro na resposta da API: chave '{e}' não encontrada")
            logger.error(f"Resposta completa: {json.dumps(result, indent=2)}")
            return f"❌ Erro na resposta da API: chave '{e}' não encontrada"
        except Exception as e:
            logger.error(f"❌ Erro inesperado: {str(e)}", exc_info=True)
            return f"❌ Erro inesperado: {str(e)}"
    
    def _call_azure_api(self, messages: List[Dict[str, str]], 
                        image_data: List[Dict] = None) -> str:
        """
        Implementação para Azure OpenAI API.
        Suporta envio de imagens em base64 no formato multimodal.
        """
        logger.info(f"🔵 Iniciando chamada Azure API - Modelo: {self.config['model']}")
        logger.info(f"📊 Total de mensagens: {len(messages)}")
        logger.info(f"🖼️ Total de imagens: {len(image_data) if image_data else 0}")
        
        # Validação da API key
        api_key = self.config.get('api_key', '')
        if not api_key:
            logger.error("❌ API key não encontrada na configuração!")
            return "❌ Erro: API key não configurada"
        
        logger.info(f"🔑 API Key presente: {len(api_key)} caracteres")
        logger.info(f"🔑 Início da key: {api_key[:10]}...")
        
        headers = {
            "api-key": api_key,
            "Content-Type": "application/json"
        }
        
        # URL para Azure inclui o nome do deployment e a versão da API
        endpoint = f"{self.config['endpoint']}/openai/deployments/{self.config['model']}/chat/completions?api-version={self.config['api_version']}"
        
        # Prepara mensagens com imagens se houver
        formatted_messages = []
        
        # Se há imagens, usa formato multimodal para a última mensagem do usuário
        if image_data:
            logger.info("🎨 Preparando formato multimodal com imagens...")
            
            # Adiciona todas as mensagens anteriores normalmente
            for msg in messages[:-1]:
                formatted_messages.append(msg)
            
            # Formata a última mensagem do usuário com imagens
            last_msg = messages[-1]
            if last_msg["role"] == "user":
                content = []
                
                # Adiciona o texto da mensagem
                content.append({"type": "text", "text": last_msg["content"]})
                
                # Adiciona todas as imagens
                for idx, img in enumerate(image_data):
                    image_url = f"data:{img['mime_type']};base64,{img['data']}"
                    logger.info(f"📸 Imagem {idx+1}: {img['name']} ({img['mime_type']}) - {len(img['data'])} chars base64")
                    content.append({
                        "type": "image_url",
                        "image_url": {
                            "url": image_url
                        }
                    })
                
                formatted_messages.append({
                    "role": "user",
                    "content": content
                })
            else:
                formatted_messages.append(last_msg)
        else:
            # Sem imagens, usa formato padrão
            logger.info("📝 Usando formato padrão (sem imagens)")
            formatted_messages = messages
        
        payload = {
            "messages": formatted_messages,
            "max_tokens": 1000,
            "temperature": 0.7
        }
        
        # Log do payload (sem base64 completo para não poluir)
        payload_log = json.dumps(payload, indent=2, ensure_ascii=False)
        if image_data:
            # Trunca base64 no log
            payload_log = payload_log[:1000] + "... [truncado]"
        logger.info(f"📤 Payload preparado:\n{payload_log}")
        
        try:
            logger.info(f"🚀 Enviando requisição para: {endpoint}")
            response = requests.post(
                endpoint,
                headers=headers,
                json=payload,
                timeout=30
            )
            
            logger.info(f"📥 Resposta recebida - Status: {response.status_code}")
            
            # Log do body da resposta em caso de erro
            if response.status_code != 200:
                logger.error(f"❌ Erro HTTP {response.status_code}: {response.text}")
                
                # Mensagens específicas para erros comuns
                if response.status_code == 401:
                    logger.error("🔐 Erro 401 - Unauthorized: Verifique se a API key do Azure está correta")
                elif response.status_code == 429:
                    logger.error("⏱️ Erro 429 - Rate Limit: Muitas requisições")
                elif response.status_code == 400:
                    logger.error("📋 Erro 400 - Bad Request: Problema no formato da requisição")
                elif response.status_code == 404:
                    logger.error("🔍 Erro 404 - Not Found: Verifique o endpoint e nome do deployment")
            
            response.raise_for_status()
            
            result = response.json()
            logger.info("✅ Resposta processada com sucesso")
            
            # Tenta pegar output_text primeiro (para modelos que usam esse formato)
            if "output_text" in result:
                logger.info("📄 Usando campo 'output_text' da resposta")
                return result["output_text"]
            
            # Fallback para formato padrão OpenAI
            logger.info("📄 Usando campo 'choices[0].message.content' da resposta")
            return result["choices"][0]["message"]["content"]
        
        except requests.exceptions.RequestException as e:
            logger.error(f"❌ Erro de conexão Azure: {str(e)}")
            return f"❌ Erro de conexão Azure: {str(e)}"
        except KeyError as e:
            logger.error(f"❌ Erro na resposta da API Azure: chave '{e}' não encontrada")
            logger.error(f"Resposta completa: {json.dumps(result, indent=2)}")
            return f"❌ Erro na resposta da API Azure: chave '{e}' não encontrada"
        except Exception as e:
            logger.error(f"❌ Erro inesperado Azure: {str(e)}", exc_info=True)
            return f"❌ Erro inesperado Azure: {str(e)}"