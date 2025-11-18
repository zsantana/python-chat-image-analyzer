import base64
from io import BytesIO
from PIL import Image
from typing import Dict, Any, Optional
from config import SUPPORTED_IMAGE_TYPES, SUPPORTED_DOCUMENT_TYPES

class FileHandler:
    """Processa e prepara arquivos para envio ao LLM."""
    
    def __init__(self):
        self.uploaded_files = []
    
    def process_file(self, uploaded_file) -> Optional[Dict[str, Any]]:
        """
        Processa um arquivo enviado.
        
        Args:
            uploaded_file: Arquivo do Streamlit file_uploader
            
        Returns:
            Dicionário com informações do arquivo processado
        """
        if uploaded_file is None:
            return None
        
        file_extension = uploaded_file.name.split('.')[-1].lower()
        
        # Processa imagens
        if file_extension in SUPPORTED_IMAGE_TYPES:
            return self._process_image(uploaded_file)
        
        # Processa documentos de texto
        elif file_extension in SUPPORTED_DOCUMENT_TYPES:
            return self._process_document(uploaded_file)
        
        else:
            return {
                "type": "unsupported",
                "name": uploaded_file.name,
                "error": f"Tipo de arquivo não suportado: {file_extension}"
            }
    
    def _process_image(self, uploaded_file) -> Dict[str, Any]:
        """
        Processa uma imagem e converte para base64.
        
        Args:
            uploaded_file: Arquivo de imagem
            
        Returns:
            Dicionário com dados da imagem
        """
        try:
            # Abre a imagem
            image = Image.open(uploaded_file)
            
            # Redimensiona se for muito grande (máximo 2000px)
            max_size = 2000
            if max(image.size) > max_size:
                ratio = max_size / max(image.size)
                new_size = tuple(int(dim * ratio) for dim in image.size)
                image = image.resize(new_size, Image.Resampling.LANCZOS)
            
            # Converte para RGB se necessário
            if image.mode in ('RGBA', 'LA', 'P'):
                background = Image.new('RGB', image.size, (255, 255, 255))
                if image.mode == 'P':
                    image = image.convert('RGBA')
                background.paste(image, mask=image.split()[-1] if image.mode in ('RGBA', 'LA') else None)
                image = background
            
            # Converte para base64
            buffered = BytesIO()
            image.save(buffered, format="JPEG", quality=85)
            img_base64 = base64.b64encode(buffered.getvalue()).decode()
            
            return {
                "type": "image",
                "name": uploaded_file.name,
                "data": img_base64,
                "mime_type": "image/jpeg",
                "size": image.size,
                "description": f"Imagem: {uploaded_file.name} ({image.size[0]}x{image.size[1]}px)"
            }
        
        except Exception as e:
            return {
                "type": "error",
                "name": uploaded_file.name,
                "error": f"Erro ao processar imagem: {str(e)}"
            }
    
    def _process_document(self, uploaded_file) -> Dict[str, Any]:
        """
        Processa um documento de texto.
        
        Args:
            uploaded_file: Arquivo de documento
            
        Returns:
            Dicionário com dados do documento
        """
        try:
            # Lê o conteúdo do arquivo
            content = uploaded_file.read()
            
            # Tenta decodificar como texto
            try:
                text_content = content.decode('utf-8')
            except:
                text_content = content.decode('latin-1')
            
            # Limita o tamanho do texto (máximo 10000 caracteres)
            if len(text_content) > 10000:
                text_content = text_content[:10000] + "\\n\\n[Texto truncado...]"
            
            return {
                "type": "document",
                "name": uploaded_file.name,
                "content": text_content,
                "description": f"Documento: {uploaded_file.name} ({len(text_content)} caracteres)"
            }
        
        except Exception as e:
            return {
                "type": "error",
                "name": uploaded_file.name,
                "error": f"Erro ao processar documento: {str(e)}"
            }
    
    def add_file(self, processed_file: Dict[str, Any]):
        """Adiciona um arquivo processado à lista."""
        if processed_file and processed_file.get("type") not in ["error", "unsupported"]:
            self.uploaded_files.append(processed_file)
    
    def get_files(self):
        """Retorna lista de arquivos processados."""
        return self.uploaded_files
    
    def clear_files(self):
        """Limpa a lista de arquivos."""
        self.uploaded_files = []
    
    def format_for_llm(self) -> str:
        """
        Formata os arquivos para incluir no contexto do LLM.
        
        Returns:
            String formatada com informações dos arquivos
        """
        if not self.uploaded_files:
            return ""
        
        context_parts = ["\\n\\n--- Arquivos Anexados ---\\n"]
        
        for file_data in self.uploaded_files:
            if file_data["type"] == "image":
                context_parts.append(f"[IMAGEM: {file_data['description']}]")
            elif file_data["type"] == "document":
                context_parts.append(f"\\n{file_data['description']}:\\n{file_data['content']}\\n")
        
        return "\\n".join(context_parts)