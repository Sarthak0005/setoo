"""
API client for communicating with Django backend.
"""

import requests
import json
from typing import Dict, Any, Optional


class APIClient:
    """Client for communicating with the Django REST API."""

    def __init__(self, base_url: str, token: Optional[str] = None):
        """
        Initialize API client.
        
        Args:
            base_url: Base URL of the API
            token: Optional authentication token
        """
        self.base_url = base_url
        self.token = token
        self.session = requests.Session()
        
        print(f"DEBUG APIClient: Initializing with token: {token[:20]}..." if token else "DEBUG APIClient: No token provided")
        
        if token:
            self.session.headers.update({
                'Authorization': f'Token {token}',
                'Content-Type': 'application/json'
            })
            print(f"DEBUG APIClient: Authorization header set to: Token {token[:20]}...")

    def _handle_request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """
        Handle HTTP requests with error handling.
        
        Args:
            method: HTTP method
            endpoint: API endpoint
            **kwargs: Additional request arguments
            
        Returns:
            Response dictionary
        """
        try:
            url = f"{self.base_url}{endpoint}"
            response = self.session.request(method, url, **kwargs, timeout=10)
            
            if response.status_code == 200 or response.status_code == 201:
                # Backend already returns proper format, return directly
                return response.json() if response.text else {'success': True}
            else:
                data = response.json() if response.text else {}
                # If backend returns error in standard format, return as-is
                if isinstance(data, dict) and 'success' in data:
                    return data
                # Otherwise wrap the error
                return {
                    'success': False,
                    'error': data.get('error') or data.get('detail', f'HTTP {response.status_code}')
                }
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'error': f'Request failed: {str(e)}'
            }

    # Authentication endpoints
    def register_user(self, username: str, email: str, image_data: str, 
                     first_name: str = '', last_name: str = '') -> Dict[str, Any]:
        """Register a new user with face encoding."""
        return self._handle_request(
            'POST',
            '/auth/auth/register/',
            json={
                'username': username,
                'email': email,
                'image_data': image_data,
                'first_name': first_name,
                'last_name': last_name
            }
        )

    def authenticate_face(self, image_data: str) -> Dict[str, Any]:
        """Authenticate user using face recognition."""
        return self._handle_request(
            'POST',
            '/auth/auth/authenticate_face/',
            json={'image_data': image_data}
        )

    def logout(self) -> Dict[str, Any]:
        """Logout current user."""
        return self._handle_request('POST', '/auth/auth/logout/')

    def get_user_info(self) -> Dict[str, Any]:
        """Get current user information."""
        return self._handle_request('GET', '/auth/auth/me/')

    # Conversation endpoints
    # def create_conversation(self, title: str = 'New Conversation') -> Dict[str, Any]:
    #     """Create a new conversation."""
       
    #     return self._handle_request(
    #         'POST',
    #         '/chatbot/conversations/create_conversation/',
    #         json={'title': title}
    #     )

    # def get_conversations(self) -> Dict[str, Any]:
    #     """Get all user conversations."""
    #     return self._handle_request('GET', '/chatbot/conversations/')

    # def get_conversation(self, conversation_id: int) -> Dict[str, Any]:
    #     """Get specific conversation with messages."""
    #     return self._handle_request('GET', f'/chatbot/conversations/{conversation_id}/')

    # def send_message(self, conversation_id: int, content: str) -> Dict[str, Any]:
    #     """Send message to conversation."""
    #     return self._handle_request(
    #         'POST',
    #         f'/chatbot/conversations/{conversation_id}/send_message/',
    #         json={'content': content, 'conversation_id': conversation_id}
    #     )

    # def delete_message(self, conversation_id: int, message_id: int) -> Dict[str, Any]:
    #     """Delete a message from conversation."""
    #     return self._handle_request(
    #         'DELETE',
    #         f'/chatbot/conversations/{conversation_id}/delete_message/',
    #         json={'message_id': message_id}
    #     )

    def chat(self, query,history) :
        print("in chat")
        session = requests.Session()
        if self.token:
            session.headers.update({'Authorization': f'Token {self.token}'})
        try:
            url = f"{self.base_url}/chatbot/conversations/"
            response = session.post(url,   json={"query": query,"history": history})
            print("response:", response)
            if response.status_code in [200, 201]:
                return {'success': True, 'data': response.json()}
            else:
                return {'success': False, 'error': f'HTTP {response.status_code}'}
        except Exception as e:
            return {'success': False, 'error': str(e)}
        

    # Document endpoints
    def upload_document(self, file, title: str, doc_type: str = 'pdf') -> Dict[str, Any]:
        """Upload a document."""
        
        files = {'file': file}
        data = {'title': title, 'document_type': doc_type}
        
        # Create a new session for multipart request
        session = requests.Session()
        if self.token:
            session.headers.update({'Authorization': f'Token {self.token}'})
        
        try:
            url = f"{self.base_url}/knowledge/documents/"
            response = session.post(url, files=files, data=data, timeout=30)
            
            if response.status_code in [200, 201]:
                return {'success': True, 'data': response.json()}
            else:
                return {'success': False, 'error': f'HTTP {response.status_code}'}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    # def get_documents(self) -> Dict[str, Any]:
    #     """Get user's documents."""
    #     return self._handle_request('GET', '/knowledge/documents/')

    # def index_document(self, document_id: int) -> Dict[str, Any]:
    #     """Index document to vector database."""
    #     return self._handle_request(
    #         'POST',
    #         f'/knowledge/documents/{document_id}/index/'
    #     )

    # # Knowledge base endpoints
    # def get_interview_questions(self) -> Dict[str, Any]:
    #     """Get interview questions."""
    #     return self._handle_request('GET', '/knowledge/questions/')

    # def get_game_archetypes(self) -> Dict[str, Any]:
    #     """Get game archetypes."""
    #     return self._handle_request('GET', '/knowledge/archetypes/')

    # def get_stat_systems(self) -> Dict[str, Any]:
    #     """Get stat systems."""
    #     return self._handle_request('GET', '/knowledge/stat-systems/')
