import streamlit as st
from config import AVAILABLE_MODELS, validate_api_configs, get_available_models
from llm_service import LLMService

def render_sidebar():
    """Renderiza a barra lateral com opções."""
    with st.sidebar:
        st.header("⚙️ Configurações")
        
        # Verificação de configurações
        missing_configs = validate_api_configs()
        if missing_configs:
            st.warning("⚠️ **Configurações faltantes:**")
            for config in missing_configs:
                st.text(f"• {config}")
            st.info("📝 Edite o arquivo `.env` com suas credenciais reais.")
        
        # Seleção de modelo
        st.subheader("Modelo LLM")
        available_models = get_available_models()
        
        # Garante que o modelo selecionado esteja na lista disponível
        if st.session_state.selected_model not in available_models:
            st.session_state.selected_model = available_models[0]
        
        selected_model = st.selectbox(
            "Escolha o modelo:",
            available_models,
            index=available_models.index(st.session_state.selected_model),
            key="model_selector"
        )
        
        if selected_model != st.session_state.selected_model:
            st.session_state.selected_model = selected_model
            st.rerun()
        
        st.markdown("---")
        
        # Upload de arquivos
        st.subheader("📎 Anexar Arquivos")
        uploaded_file = st.file_uploader(
            "Envie imagens ou documentos:",
            type=["jpg", "jpeg", "png", "gif", "bmp", "webp", "txt", "pdf", "docx", "csv"],
            help="Arquivos serão incluídos no contexto da conversa"
        )
        
        if uploaded_file:
            processed_file = st.session_state.file_handler.process_file(uploaded_file)
            
            if processed_file:
                if processed_file["type"] == "error":
                    st.error(f"❌ {processed_file['error']}")
                elif processed_file["type"] == "unsupported":
                    st.warning(f"⚠️ {processed_file['error']}")
                else:
                    # Verifica se o arquivo já foi adicionado
                    current_files = st.session_state.file_handler.get_files()
                    file_already_added = any(f['name'] == processed_file['name'] for f in current_files)
                    
                    if not file_already_added:
                        st.session_state.file_handler.add_file(processed_file)
                        st.success(f"✅ {processed_file['description']} - Adicionado ao contexto!")
                        st.rerun()
                    else:
                        st.info(f"ℹ️ {processed_file['description']} - Já está no contexto")
        
        # Exibe arquivos anexados
        current_files = st.session_state.file_handler.get_files()
        if current_files:
            st.subheader("📋 Arquivos Anexados")
            for idx, file_data in enumerate(current_files):
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.text(f"• {file_data['name']}")
                with col2:
                    if st.button("🗑️", key=f"remove_{idx}"):
                        current_files.pop(idx)
                        st.rerun()
            
            if st.button("Limpar todos"):
                st.session_state.file_handler.clear_files()
                st.rerun()
        
        st.markdown("---")
        
        # Informações da conversa
        st.subheader("📊 Informações")
        message_count = st.session_state.chat_manager.get_message_count()
        st.info(f"💬 Mensagens: {message_count}")
        st.info(f"🤖 Modelo: {st.session_state.selected_model}")
        
        # Botões de ação
        st.markdown("---")
        if st.button("🗑️ Limpar Conversa", use_container_width=True):
            st.session_state.chat_manager.clear_history()
            st.session_state.file_handler.clear_files()
            st.rerun()
        
        if st.button("💾 Exportar Conversa", use_container_width=True):
            history_text = st.session_state.chat_manager.export_history()
            st.download_button(
                label="📥 Download",
                data=history_text,
                file_name="conversa_llm.txt",
                mime="text/plain"
            )

def render_chat_interface():
    """Renderiza a interface principal de chat."""
    chat_manager = st.session_state.chat_manager
    
    # Container para o histórico de mensagens
    chat_container = st.container()
    
    with chat_container:
        messages = chat_manager.get_messages()
        
        if not messages:
            st.info("👋 Olá! Comece uma conversa digitando sua mensagem abaixo.")
        else:
            for idx, message in enumerate(messages):
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])
                    
                    # Exibe anexos permanentes se houver
                    if message.get("attachments"):
                        with st.expander("📎 Ver anexos"):
                            for attachment in message["attachments"]:
                                if attachment["type"] == "image":
                                    st.image(
                                        f"data:image/jpeg;base64,{attachment['data']}",
                                        caption=attachment["name"],
                                        use_container_width=True
                                    )
                                elif attachment["type"] == "document":
                                    st.text(attachment["description"])
                    
                    # Exibe anexos temporários apenas na mensagem recém-enviada
                    elif (st.session_state.get('temp_attachments') and 
                          idx == st.session_state.get('temp_attachments_message_index')):
                        with st.expander("📎 Ver anexos"):
                            for attachment in st.session_state.temp_attachments:
                                if attachment["type"] == "image":
                                    st.image(
                                        f"data:image/jpeg;base64,{attachment['data']}",
                                        caption=attachment["name"],
                                        use_container_width=True
                                    )
                                elif attachment["type"] == "document":
                                    st.text(attachment["description"])
    
    # Input de mensagem do usuário
    user_input = st.chat_input("Digite sua mensagem...")
    
    if user_input:
        # Coleta arquivos anexados
        attached_files = st.session_state.file_handler.get_files()
        image_data = [f for f in attached_files if f["type"] == "image"]
        
        # Adiciona contexto de documentos à mensagem
        full_message = user_input
        file_context = st.session_state.file_handler.format_for_llm()
        if file_context:
            full_message += file_context
        
        # Salva anexos temporariamente para exibição única
        if attached_files:
            st.session_state.temp_attachments = attached_files.copy()
            st.session_state.temp_attachments_message_index = len(chat_manager.get_messages())
        
        # Adiciona mensagem do usuário SEM anexos no histórico permanente
        chat_manager.add_message("user", user_input)
        
        # Limpa arquivos do handler para não aparecer nas próximas mensagens
        st.session_state.file_handler.clear_files()
        
        # Exibe mensagem do usuário COM anexos (temporário, só nesta renderização)
        with st.chat_message("user"):
            st.markdown(user_input)
            if st.session_state.get('temp_attachments'):
                with st.expander("📎 Ver anexos"):
                    for attachment in st.session_state.temp_attachments:
                        if attachment["type"] == "image":
                            st.image(
                                f"data:image/jpeg;base64,{attachment['data']}",
                                caption=attachment["name"],
                                use_container_width=True
                            )
                        elif attachment["type"] == "document":
                            st.text(attachment["description"])
        
        # Gera resposta do assistente
        with st.chat_message("assistant"):
            with st.spinner("Pensando..."):
                llm_service = LLMService(st.session_state.selected_model)
                
                # Prepara contexto da conversa
                conversation_context = chat_manager.get_conversation_context()
                
                # Envia para o LLM
                response = llm_service.send_message(
                    conversation_context,
                    image_data if image_data else None
                )
                
                st.markdown(response)
                
                # Adiciona resposta ao histórico
                chat_manager.add_message("assistant", response)
        
        # Recarrega a página para atualizar
        st.rerun()
    
    # Limpa anexos temporários após a primeira renderização completa
    # (isto acontece na próxima interação do usuário)
    elif st.session_state.get('temp_attachments'):
        # Se já passou da primeira renderização, limpa os anexos temporários
        if len(chat_manager.get_messages()) > st.session_state.get('temp_attachments_message_index', -1) + 1:
            if 'temp_attachments' in st.session_state:
                del st.session_state.temp_attachments
            if 'temp_attachments_message_index' in st.session_state:
                del st.session_state.temp_attachments_message_index