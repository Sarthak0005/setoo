"""
Authentication page for face-based login.
"""

import streamlit as st
import cv2
import base64
import requests
from PIL import Image
import io
from datetime import datetime

from utils.api_client import APIClient

API_URL = "http://localhost:8000/api"


def show_auth_page():
    """Display authentication page with face recognition."""
    
    st.title("🎮 Game Character Designer Interviewer")
    st.subheader("Face-Based Authentication System")
    
    # Create tabs for login and registration
    tab1, tab2 = st.tabs(["Login", "Register"])
    
    with tab1:
        """
        Display login page with face recognition.
        """
        st.header("Login with Face Recognition")
        st.info("📷 Enable your webcam and take a photo to authenticate.")
        
        # Use st.camera_input for face capture
        camera_photo = st.camera_input("Capture your face")
        
        if camera_photo:
            # Display the captured image
            st.image(camera_photo, caption="Captured Image", width=300)
            
            # Convert to base64
            image_bytes = camera_photo.getvalue()
            image_base64 = base64.b64encode(image_bytes).decode()
            
            if st.button("Authenticate", key="auth_button"):
                with st.spinner("🔍 Recognizing face..."):
                    # Call authentication API
                    api_client = APIClient(API_URL)
                    result = api_client.authenticate_face(image_base64)
                    
                    if result.get('success'):
                        st.success("✅ Authentication successful!")
                        st.session_state.authenticated = True
                        st.session_state.token = result['data']['token']
                        st.session_state.user = result['data']['user']
                        st.rerun()
                    else:
                        st.error(f"❌ Authentication failed: {result.get('error', 'Unknown error')}")
    
    with tab2:
        """
        Display registration page.
        """
        st.header("Register with Face Recognition")
        st.info("📷 Create a new account by registering your face.")
        
        col1, col2 = st.columns(2)
        
        with col1:
            username = st.text_input("Username")
            email = st.text_input("Email")
        
        with col2:
            first_name = st.text_input("First Name")
            last_name = st.text_input("Last Name")
        
        st.markdown("---")
        st.subheader("📷 Capture Face")
        camera_photo = st.camera_input("Capture your face for registration")
        
        if camera_photo:
            st.image(camera_photo, caption="Captured Image", width=300)
            
            if st.button("Register", key="register_button"):
                if not username or not email:
                    st.error("Please fill in username and email")
                else:
                    with st.spinner("📝 Creating account with face recognition..."):
                        # Convert to base64
                        image_bytes = camera_photo.getvalue()
                        image_base64 = base64.b64encode(image_bytes).decode()
                        
                        # Call registration API
                        api_client = APIClient(API_URL)
                        result = api_client.register_user(
                            username=username,
                            email=email,
                            image_data=image_base64,
                            first_name=first_name,
                            last_name=last_name
                        )
                        
                        if result.get('success'):
                            st.success("✅ Registration successful! Please login now.")
                            st.session_state['show_login'] = True
                            st.rerun()
                        else:
                            st.error(f"❌ Registration failed: {result.get('error', 'Unknown error')}")


if __name__ == "__main__":
    show_auth_page()
