from rest_framework.authentication import TokenAuthentication
from rest_framework.exceptions import AuthenticationFailed
from firebase_admin import auth as firebase_auth
from apps.core.firebase_admin_client import initialize_firebase_admin
from apps.auth_app.models import User
import logging

logger = logging.getLogger(__name__)


class FirebaseAuthentication(TokenAuthentication):
    """
    Firebase ID token authentication for DRF.
    Verifies Firebase tokens and creates/updates user records.
    """
    
    def authenticate(self, request):
        # Get Authorization header
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        if not auth_header.startswith('Bearer '):
            logger.debug('No Bearer token found in Authorization header: %r', auth_header)
            return None
        
        try:
            id_token = auth_header.split(' ', 1)[1].strip()
            if not id_token:
                raise AuthenticationFailed('Empty token')
        except IndexError:
            raise AuthenticationFailed('Invalid Authorization header format')
        
        try:
            # Initialize Firebase Admin if not already done
            initialize_firebase_admin()
            
            # Verify the token
            token_payload = firebase_auth.verify_id_token(id_token)
            uid = token_payload.get('uid')
            
            # Get or create user
            user = self._get_or_create_user(token_payload)
            
            # Store token payload in request for later use
            request.firebase_token_payload = token_payload
            
            return (user, None)
        
        except firebase_auth.InvalidIdTokenError:
            logger.warning('Invalid Firebase token for request: %s', getattr(request, 'path', 'unknown'))
            raise AuthenticationFailed('Invalid Firebase token')
        except firebase_auth.ExpiredIdTokenError:
            logger.warning('Expired Firebase token for request: %s', getattr(request, 'path', 'unknown'))
            raise AuthenticationFailed('Firebase token has expired')
        except Exception as exc:
            logger.exception('Unexpected error during Firebase authentication')
            # Don't leak internal exception details to clients; log them and return a generic message
            raise AuthenticationFailed('Authentication failed')
    
    def _get_or_create_user(self, token_payload):
        """Get or create user from Firebase token payload"""
        uid = token_payload.get('uid')
        
        try:
            user = User.objects.get(uid=uid)
        except User.DoesNotExist:
            # Create new user
            user = User.objects.create(
                uid=uid,
                email=token_payload.get('email', ''),
                display_name=token_payload.get('name', ''),
                role='STAFF',
                department='',
            )
        
        return user
