import streamlit as st
from config import PAGE_CONFIG, get_available_models
from chat_manager import ChatManager
from file_handler import FileHandler
from ui_components import render_sidebar, render_chat_interface

def initialize_session_state():
    """Inicializa o estado da sessão do Streamlit."""
    if 'chat_manager' not in st.session_state:
        st.session_state.chat_manager = ChatManager()
    if 'selected_model' not in st.session_state:
        available_models = get_available_models()
        st.session_state.selected_model = available_models[0]
    if 'file_handler' not in st.session_state:
        st.session_state.file_handler = FileHandler()

def main():
    """Função principal da aplicação."""
    st.set_page_config(**PAGE_CONFIG)
    
    initialize_session_state()
    
    st.title("💬 Chat com LLM")
    
    # Renderiza sidebar com opções
    render_sidebar()
    
    # Renderiza interface de chat
    render_chat_interface()

if __name__ == "__main__":
    main()