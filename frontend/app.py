"""
Main Streamlit application for the Intelligent RAG-Based Chatbot.
"""

import streamlit as st
import os
from pathlib import Path

# Set page configuration
st.set_page_config(
    page_title="Game Character Designer Interviewer",
    page_icon="🎮",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Add custom CSS
st.markdown("""
<style>
    .main {
        padding: 2rem;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
    .user-message {
        background-color: #e3f2fd;
        border-left: 4px solid #2196f3;
    }
    .assistant-message {
        background-color: #f5f5f5;
        border-left: 4px solid #4caf50;
    }
    .agent-response {
        background-color: #fff9c4;
        border-left: 4px solid #fbc02d;
        font-size: 0.9rem;
        padding: 0.75rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state - ALL at once for reliability
def initialize_session_state():
    """Initialize all session state variables."""
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'token' not in st.session_state:
        st.session_state.token = None
    if 'user' not in st.session_state:
        st.session_state.user = None
    if 'guest_mode' not in st.session_state:
        st.session_state.guest_mode = True
    if 'current_conversation' not in st.session_state:
        st.session_state.current_conversation = None
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    if 'show_auth_modal' not in st.session_state:
        st.session_state.show_auth_modal = False
    if 'show_auth_details' not in st.session_state:
        st.session_state.show_auth_details = None

# Call initialization first thing
initialize_session_state()

# Import pages
from pages.dashboard import show_dashboard_page

# Main app logic - Always show dashboard (with guest mode if not authenticated)
show_dashboard_page()
