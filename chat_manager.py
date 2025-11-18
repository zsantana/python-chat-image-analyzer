from typing import List, Dict, Any
from datetime import datetime

class ChatManager:
    """Gerencia o histórico e interações do chat."""
    
    def __init__(self):
        self.messages: List[Dict[str, Any]] = []
    
    def add_message(self, role: str, content: str, attachments: List[Dict] = None):
        """
        Adiciona uma mensagem ao histórico.
        
        Args:
            role: 'user' ou 'assistant'
            content: Conteúdo da mensagem
            attachments: Lista de anexos (opcional)
        """
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "attachments": attachments or []
        }
        self.messages.append(message)
    
    def get_messages(self) -> List[Dict[str, Any]]:
        """Retorna todas as mensagens do histórico."""
        return self.messages
    
    def get_conversation_context(self) -> List[Dict[str, str]]:
        """
        Retorna o contexto da conversa formatado para a API.
        Remove timestamps e attachments para envio.
        """
        return [
            {"role": msg["role"], "content": msg["content"]}
            for msg in self.messages
        ]
    
    def clear_history(self):
        """Limpa o histórico de mensagens."""
        self.messages = []
    
    def get_message_count(self) -> int:
        """Retorna o número total de mensagens."""
        return len(self.messages)
    
    def export_history(self) -> str:
        """Exporta o histórico em formato texto."""
        exported = []
        for msg in self.messages:
            role_label = "Você" if msg["role"] == "user" else "Assistente"
            exported.append(f"[{msg['timestamp']}] {role_label}: {msg['content']}")
        return "\\n\\n".join(exported)