"""
Dashboard page showing conversations and chat interface.
"""

import streamlit as st
import base64
from utils.api_client import APIClient

API_URL = "http://localhost:8000/api"


def show_auth_modal():
    """Display authentication modal with face capture."""
    st.markdown("---")
    st.subheader("🔐 Authentication Required")
    st.info("Please authenticate to send messages and save conversations.")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🔑 Login with Face", use_container_width=True):
            st.session_state.show_auth_details = 'login'
            st.rerun()
    
    with col2:
        if st.button("📝 Register with Face", use_container_width=True):
            st.session_state.show_auth_details = 'register'
            st.rerun()
    
    # Show login form if clicked
    if st.session_state.get('show_auth_details') == 'login':
        st.write("📷 **Capture your face to login:**")
        camera_photo = st.camera_input("Take a photo", key="login_camera")
        
        if camera_photo:
            st.image(camera_photo, caption="Your Face", width=250)
            if st.button("Login", key="login_submit"):
                image_bytes = camera_photo.getvalue()
                image_base64 = base64.b64encode(image_bytes).decode()
                
                with st.spinner("🔍 Recognizing your face..."):
                    api_client = APIClient(API_URL)
                    result = api_client.authenticate_face(image_base64)
                    
                    if result.get('success'):
                        st.session_state.authenticated = True
                        st.session_state.token = result['data']['token']
                        st.session_state.user = result['data']['user']
                        st.session_state.guest_mode = False
                        st.session_state.show_auth_details = None
                        st.success("✅ Authentication successful!")
                        st.rerun()
                    else:
                        st.error(f"❌ Authentication failed: {result.get('error', 'Unknown error')}")
    
    # Show register form if clicked
    elif st.session_state.get('show_auth_details') == 'register':
        col1, col2 = st.columns(2)
        with col1:
            username = st.text_input("Username", key="reg_username")
        with col2:
            email = st.text_input("Email", key="reg_email")
        
        st.write("📷 **Capture your face to register:**")
        camera_photo = st.camera_input("Take a photo", key="register_camera")
        
        if camera_photo:
            st.image(camera_photo, caption="Your Face", width=250)
            if st.button("Register", key="register_submit"):
                if not username or not email:
                    st.error("Please fill in all fields")
                else:
                    image_bytes = camera_photo.getvalue()
                    image_base64 = base64.b64encode(image_bytes).decode()
                    
                    with st.spinner("📝 Registering..."):
                        api_client = APIClient(API_URL)
                        result = api_client.register_user(
                            username=username,
                            email=email,
                            image_data=image_base64
                            
                        )
                        
                        if result.get('success'):
                            st.session_state.authenticated = True
                            st.session_state.token = result['data']['token']
                            st.session_state.user = result['data']['user']
                            st.session_state.guest_mode = False
                            st.session_state.show_auth_details = None
                            st.success("✅ Registration successful!")
                            st.rerun()
                        else:
                            st.error(f"❌ Registration failed: {result.get('error', 'Unknown error')}")


def show_dashboard_page():
    """Display main dashboard with conversation management."""
    if "guest_mode" not in st.session_state:
        st.session_state.guest_mode = True
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False

    if "token" not in st.session_state:
        st.session_state.token = None

    if "user" not in st.session_state:
        st.session_state.user = None

    if "show_auth_modal" not in st.session_state:
        st.session_state.show_auth_modal = False

    # Header with login button for guests
    col1, col2 = st.columns([1, 0.2])
    with col1:
        st.title("🎮 Interview Chatbot")
    with col2:
        if st.session_state.guest_mode:
            if st.button("🔑 Login/Register", key="header_login"):
                st.session_state.show_auth_modal = True
        else:
            if st.button("🚪 Logout", key="header_logout"):
                st.session_state.authenticated = False
                st.session_state.token = None
                st.session_state.user = None
                st.session_state.guest_mode = True
                st.rerun()
    
    # Auth modal will be shown within chat_page if needed
    
    # Sidebar
    with st.sidebar:
        st.title("🎮 Interview Chatbot")
        st.markdown("---")
        
        # User info
        if not st.session_state.guest_mode:
            st.write(f"**User:** {st.session_state.user['username']}")
            st.write(f"**Email:** {st.session_state.user['email']}")
        else:
            st.write("**Mode:** Guest (Anonymous)")
        
        st.markdown("---")
        
        # Navigation
        page = st.radio(
            "Navigation",
            ["Chat", "Documents",  "Settings"]
        )
        
        st.markdown("---")
    
    # Main content
    if page == "Chat":
        show_chat_page()
    elif page == "Documents":
        show_documents_page() if not st.session_state.guest_mode else st.info("Please login to manage documents")
    
    elif page == "Settings":
        show_settings_page()


def show_chat_page():
    """Display chat interface."""
    
    
    
    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    for msg in st.session_state.messages:
      
        if msg["role"] == "user":
            st.markdown(f"**You:** {msg['content']}")
        else:
            st.markdown(f"**Agent:** {msg['content']['answer']}")

    # Input box
    user_input = st.text_input(
        "Ask something:",
        placeholder="Ask about your document..."
    )

    if st.button("Send") and user_input:
         # 🔥 AUTH CHECK (IMPORTANT)
        if st.session_state.get("guest_mode", True):
            st.warning("⚠️ Please login to get a response.")

            # Optional: trigger login modal
            st.session_state.show_auth_modal = True

            st.rerun()
            return   # 👈 STOP execution
        
        st.session_state.messages.append({
            "role": "user",
            "content": user_input
        })
        with st.spinner("🔄 Thinking..."):
            
            api_client = APIClient(API_URL, st.session_state.token) 
            result = api_client.chat(
                user_input,
                st.session_state.messages   # 👈 send history
            )
            
       

        if result.get("data"):
            st.session_state.messages.append({
            "role": "assistant",
            "content": result["data"]
        })
            st.markdown("### 🤖 Answer:")
            st.write(result["data"]["answer"])
        
        else:

            st.error("Something went wrong. Check if you are authenticated and try again.")

        st.rerun()
   
    
    
    # Show auth modal in chat page only if needed (not authenticated and clicked to auth)
    if st.session_state.show_auth_modal and st.session_state.guest_mode:
        st.markdown("---")
        show_auth_modal()


def show_documents_page():
    """Display document management page."""
    
    st.title("📄 Document Management")
    
    api_client = APIClient(API_URL, st.session_state.token)
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("Upload Documents")
        
        uploaded_file = st.file_uploader(
            "Upload PDF or Text File",
            type=['pdf', 'txt']
        )
        
        if uploaded_file:
            file_name = uploaded_file.name
            st.write(f"Selected: {file_name}")
            
            if st.button("Upload Document"):
                with st.spinner("⏳ Uploading and processing..."):
                    result = api_client.upload_document(
                        file=uploaded_file,
                        title=file_name.replace('.pdf', '').replace('.txt', ''),
                        doc_type='pdf' if file_name.endswith('.pdf') else 'text'
                    )
                    
                    if result.get('success'):
                        st.success("✅ Document uploaded successfully!")
                        st.rerun()
                    else:
                        st.error(f"Upload failed: {result.get('error')}")
    
    


def show_settings_page():
    """Display user settings page."""
    
    st.title("⚙️ Settings")
    
    tab1, tab2 = st.tabs(["Profile", "Preferences"])
    
    with tab1:
        st.subheader("User Profile")
        st.write(f"**Username:** {st.session_state.user['username']}")
        st.write(f"**Email:** {st.session_state.user['email']}")
        st.write(f"**Name:** {st.session_state.user.get('first_name', '')} {st.session_state.user.get('last_name', '')}")
    
    with tab2:
        st.subheader("Preferences")
        st.write("Preference settings coming soon...")


if __name__ == "__main__":
    show_dashboard_page()
