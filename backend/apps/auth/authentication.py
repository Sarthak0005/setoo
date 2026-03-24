"""
Custom authentication class for token-based authentication using AuthSession model.
"""

import logging
from rest_framework.authentication import TokenAuthentication
from rest_framework.exceptions import AuthenticationFailed
from django.utils import timezone
from .models import AuthSession

logger = logging.getLogger(__name__)


class CustomTokenAuthentication(TokenAuthentication):
    """
    Custom token authentication using AuthSession model instead of DRF's Token model.
    This allows for flexible session management with expiration, IP tracking, etc.
    """
    
    keyword = 'Token'  # Use 'Token' keyword instead of 'Bearer'
    
    def authenticate(self, request):
        """Override authenticate to validate token from AuthSession model."""
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        if not auth_header:
            return None
        
        try:
            result = super().authenticate(request)
            if result:
                logger.debug(f"✅ Authentication successful for user: {result[0].username}")
            return result
        except AuthenticationFailed as e:
            logger.warning(f"❌ Authentication failed: {str(e)}")
            raise
    
    def authenticate_credentials(self, key):
        """
        Authenticate the token key and return user and token.
        
        Args:
            key: The token string from Authorization header
            
        Returns:
            Tuple of (user, token) or raises AuthenticationFailed
        """
        try:
            auth_session = AuthSession.objects.select_related('user').get(token=key)
            logger.debug(f"✅ Token found in AuthSession: {auth_session.user.username}")
        except AuthSession.DoesNotExist:
            logger.debug(f"❌ Token NOT found in AuthSession")
            raise AuthenticationFailed('Invalid token.')
        
        # Check if session is active
        if not auth_session.is_active:
            logger.warning(f"❌ Session is inactive")
            raise AuthenticationFailed('Token session is inactive.')
        
        # Check if token has expired
        if timezone.now() > auth_session.expires_at:
            logger.warning(f"❌ Token has expired")
            raise AuthenticationFailed('Token has expired.')
        
        # Check if user is active
        if not auth_session.user.is_active:
            logger.warning(f"❌ User is inactive")
            raise AuthenticationFailed('User account is inactive or deleted.')
        
        logger.debug(f"✅ Authentication successful for user: {auth_session.user.username}")
        return (auth_session.user, auth_session)
