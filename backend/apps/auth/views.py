from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
import secrets

from .models import FaceEncoding, AuthSession
from .serializers import (
    UserSerializer, FaceEncodingSerializer, FaceRegistrationSerializer,
    FaceAuthenticationSerializer, AuthSessionSerializer
)
from services.face_auth_service import FaceAuthService


class AuthViewSet(viewsets.ViewSet):
    """Handle authentication operations including face recognition."""
    permission_classes = [AllowAny]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.face_auth_service = FaceAuthService()

    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def register(self, request):
        """Register a new user with face authentication."""
        
        serializer = FaceRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            try:
                print("Serializer valid!", serializer.validated_data.keys())
                # Extract face encoding from image
                face_encoding = self.face_auth_service.extract_face_encoding(
                    serializer.validated_data['image_data']
                )
                
                print(f"✅ Live face encoding shape: {face_encoding.shape if face_encoding is not None else 'None'}")
                if face_encoding is not None:
                    print(f"✅ Live encoding - Mean: {face_encoding.mean():.4f}, Min: {face_encoding.min():.4f}, Max: {face_encoding.max():.4f}")
                    print(f"✅ Live encoding first 10 values: {face_encoding[:10]}")
                
                if face_encoding is None:
                    return Response(
                        {'success': False, 'error': 'No face detected in image. Please try again.'},
                        status=status.HTTP_400_BAD_REQUEST
                    )

                # Create user
                user = User.objects.create_user(
                    username=serializer.validated_data['username'],
                    email=serializer.validated_data['email'],
                    first_name=serializer.validated_data.get('first_name', ''),
                    last_name=serializer.validated_data.get('last_name', '')
                )
                print("✅ User created")

                # Save face encoding
                FaceEncoding.objects.create(
                    user=user,
                    encoding=self.face_auth_service.serialize_encoding(face_encoding)
                )
                print("✅ Face encoding serialized and saved")
                
                # VERIFY: Read it back immediately
                saved_enc = FaceEncoding.objects.get(user=user)
                retrieved_encoding = self.face_auth_service.deserialize_encoding(saved_enc.encoding)
                print(f"✅ Retrieved encoding - Mean: {retrieved_encoding.mean():.4f}, Min: {retrieved_encoding.min():.4f}, Max: {retrieved_encoding.max():.4f}")
                print(f"✅ Retrieved encoding first 10 values: {retrieved_encoding[:10]}")
                print(f"✅ Match test distance: {self.face_auth_service.compute_face_distance(face_encoding, retrieved_encoding):.6f}")

                # Auto-login: Create authentication session
                token = secrets.token_urlsafe(64)
                expires_at = timezone.now() + timedelta(days=7)
                
                AuthSession.objects.create(
                    user=user,
                    token=token,
                    ip_address=self._get_client_ip(request),
                    user_agent=request.META.get('HTTP_USER_AGENT', ''),
                    expires_at=expires_at
                )
                print("session")
                return Response(
                    {
                        'success': True,
                        'message': 'User registered successfully',
                        'data': {
                            'token': token,
                            'user': UserSerializer(user).data,
                            'expires_at': expires_at.isoformat()
                        }
                    },
                    status=status.HTTP_201_CREATED
                )
            except Exception as e:
                return Response(
                    {'success': False, 'error': str(e)},
                    status=status.HTTP_400_BAD_REQUEST
                )
        # Debug: print validation errors
        print("Serializer validation failed!")
        print("Errors:", serializer.errors)
        print("Received data keys:", request.data.keys())
        print(request.data['email'])
        return Response(
            {'success': False, 'error': 'Validation failed', 'details': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )

    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def authenticate_face(self, request):
        """Authenticate user using face recognition."""
        serializer = FaceAuthenticationSerializer(data=request.data)
        if serializer.is_valid():
            try:
                # Extract face encoding from image
                face_encoding = self.face_auth_service.extract_face_encoding(
                    serializer.validated_data['image_data']
                )
                print(f"Live face encoding shape: {face_encoding.shape if face_encoding is not None else 'None'}")
                if face_encoding is not None:
                    print(f"Live encoding stats - Mean: {face_encoding.mean():.4f}, Min: {face_encoding.min():.4f}, Max: {face_encoding.max():.4f}")
                
                if face_encoding is None:
                    return Response(
                        {'success': False, 'error': 'No face detected in image. Please try again.'},
                        status=status.HTTP_400_BAD_REQUEST
                    )

                # Find matching user
                user = None
                min_distance = float('inf')
                
                for face_enc in FaceEncoding.objects.select_related('user'):
                    stored_encoding = self.face_auth_service.deserialize_encoding(
                        face_enc.encoding
                    )
                    print(f"Stored encoding shape for {face_enc.user.username}: {stored_encoding.shape}")
                    print(f"Stored encoding stats - Mean: {stored_encoding.mean():.4f}, Min: {stored_encoding.min():.4f}, Max: {stored_encoding.max():.4f}")
                    
                    distance = self.face_auth_service.compute_face_distance(
                        face_encoding, stored_encoding
                    )
                    print(f"Distance to user {face_enc.user.username}: {distance}")
                    if distance < min_distance:
                        min_distance = distance
                        user = face_enc.user

                print(f"Best match distance: {min_distance}, Threshold: 0.4")
                
                # Check if we found any users
                if user is None:
                    return Response(
                        {'success': False, 'error': 'No registered faces found in database.'},
                        status=status.HTTP_401_UNAUTHORIZED
                    )

                # Check if distance is within threshold (cosine distance, lower is better)
                # 0.0 = identical, 0.4 = good match, 1.0 = different
                if min_distance > 0.4:
                    return Response(
                        {'success': False, 'error': f'Face not recognized. Try a better photo. (Distance: {min_distance:.4f}, Threshold: 0.4)'},
                        status=status.HTTP_401_UNAUTHORIZED
                    )

                # Create authentication session
                token = secrets.token_urlsafe(64)
                expires_at = timezone.now() + timedelta(days=7)
                
                session = AuthSession.objects.create(
                    user=user,
                    token=token,
                    ip_address=self._get_client_ip(request),
                    user_agent=request.META.get('HTTP_USER_AGENT', ''),
                    expires_at=expires_at
                )

                return Response(
                    {
                        'message': 'Authentication successful',
                        'success': True,
                        'data': {
                            'token': token,
                            'user': UserSerializer(user).data,
                            'expires_at': expires_at.isoformat()
                        }
                    },
                    status=status.HTTP_200_OK
                )
            except Exception as e:
                return Response(
                    {'success': False, 'error': str(e)},
                    status=status.HTTP_400_BAD_REQUEST
                )
        # Debug: print validation errors
        print("Authenticate - Serializer validation failed!")
        print("Errors:", serializer.errors)
        print("Received data keys:", request.data.keys())
        return Response(
            {'success': False, 'error': 'Validation failed', 'details': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )

    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def logout(self, request):
        """Logout user and invalidate session."""
        token = request.auth
        try:
            session = AuthSession.objects.get(token=token)
            session.is_active = False
            session.save()
            return Response(
                {'message': 'Logout successful'},
                status=status.HTTP_200_OK
            )
        except AuthSession.DoesNotExist:
            return Response(
                {'error': 'Invalid session'},
                status=status.HTTP_404_NOT_FOUND
            )

    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def me(self, request):
        """Get current user information."""
        return Response(UserSerializer(request.user).data)

    @staticmethod
    def _get_client_ip(request):
        """Extract client IP address from request."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
