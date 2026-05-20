from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from apps.auth_app.models import User
from apps.auth_app.serializers import UserSerializer
from apps.core.permissions import IsAdmin


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def sync(self, request):
        """
        Sync user profile - allows user to update their profile and request a role
        Up to 10 users can self-bootstrap as ADMIN during development/testing
        """
        current_user = request.user
        payload = request.data or {}
        
        users_count = User.objects.count()
        requested_role = str(payload.get('role', current_user.role)).upper()
        
        if requested_role not in ['ADMIN', 'STAFF']:
            requested_role = 'STAFF'
        
        # Allow up to 10 users to self-bootstrap as ADMIN during development/testing
        if requested_role == 'ADMIN':
            if users_count > 10 and current_user.role != 'ADMIN':
                requested_role = current_user.role
        
        # Accept both camelCase (from frontend) and snake_case
        display_name = (
            payload.get('displayName') or
            payload.get('display_name') or
            current_user.display_name
        )
        department = (
            payload.get('department') or
            current_user.department
        )

        # Update user
        current_user.display_name = display_name
        current_user.department = department
        current_user.role = requested_role
        current_user.save()
        
        serializer = UserSerializer(current_user)
        return Response({'user': serializer.data})
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def me(self, request):
        """Get current user profile"""
        serializer = UserSerializer(request.user)
        return Response({'user': serializer.data})
    
    @action(detail=False, methods=['get'], permission_classes=[IsAdmin])
    def list_users(self, request):
        """List all users (admin only)"""
        users = User.objects.all().order_by('-created_at')
        serializer = UserSerializer(users, many=True)
        return Response({'users': serializer.data})
    
    @action(detail=False, methods=['patch'], permission_classes=[IsAdmin], url_path='(?P<uid>[^/.]+)/role')
    def update_role(self, request, uid=None):
        """Update user role (admin only)"""
        try:
            user = User.objects.get(uid=uid)
        except User.DoesNotExist:
            return Response(
                {'error': 'User not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        new_role = str(request.data.get('role', '')).upper()
        
        if new_role not in ['ADMIN', 'STAFF']:
            return Response(
                {'error': 'Invalid role'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user.role = new_role
        user.save()
        
        serializer = UserSerializer(user)
        return Response({'user': serializer.data})
