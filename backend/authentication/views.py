from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth import authenticate
from django.shortcuts import get_object_or_404
from .models import User
from .serializers import (
    UserSerializer, 
    CustomTokenObtainPairSerializer, 
    LoginSerializer, 
    SignupSerializer
)
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import permission_classes


class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer


class SignupView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = SignupSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            # Create JWT tokens for the new user
            refresh = RefreshToken.for_user(user)
            
            return Response({
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'user': UserSerializer(user).data
            }, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email']
            password = serializer.validated_data['password']
            
            # Check if email contains 'admin@' to assign admin role
            if 'admin@' in email:
                # Try to get or create admin user
                try:
                    user = User.objects.get(email=email)
                    if user.role != 'admin':
                        user.role = 'admin'
                        user.save()
                except User.DoesNotExist:
                    # Create admin user if doesn't exist
                    user = User.objects.create_user(
                        username=email.split('@')[0],
                        email=email,
                        password=password,
                        role='admin'
                    )
            else:
                # Analyst user
                try:
                    user = User.objects.get(email=email)
                    if user.role != 'analyst':
                        user.role = 'analyst'
                        user.save()
                except User.DoesNotExist:
                    # Create analyst user if doesn't exist
                    user = User.objects.create_user(
                        username=email.split('@')[0],
                        email=email,
                        password=password,
                        role='analyst'
                    )
            
            # Authenticate the user
            authenticated_user = authenticate(
                request,
                username=user.email,
                password=password
            )
            
            if authenticated_user is not None:
                # Generate tokens
                refresh = RefreshToken.for_user(authenticated_user)
                
                return Response({
                    'refresh': str(refresh),
                    'access': str(refresh.access_token),
                    'user': {
                        'id': authenticated_user.id,
                        'email': authenticated_user.email,
                        'username': authenticated_user.username,
                        'role': authenticated_user.role,
                        'is_admin': authenticated_user.is_admin,
                        'is_analyst': authenticated_user.is_analyst,
                    }
                })
            else:
                return Response(
                    {'error': 'Invalid credentials'}, 
                    status=status.HTTP_401_UNAUTHORIZED
                )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)


class AdminOnlyView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if not request.user.is_admin:
            return Response(
                {'error': 'Admin access required'}, 
                status=status.HTTP_403_FORBIDDEN
            )
        return Response({'message': 'Admin access granted'})


class AnalystOnlyView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if not request.user.is_analyst:
            return Response(
                {'error': 'Analyst access required'}, 
                status=status.HTTP_403_FORBIDDEN
            )
        return Response({'message': 'Analyst access granted'})