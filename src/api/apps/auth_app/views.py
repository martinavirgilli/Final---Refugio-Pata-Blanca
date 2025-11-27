from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
import logging

logger = logging.getLogger('apps.auth_app')


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    """
    Endpoint de login personalizado que retorna token JWT y datos del usuario.
    Compatible con el frontend React.
    """
    try:
        email = request.data.get('email')
        password = request.data.get('password')

        if not email or not password:
            logger.warning("Intento de login sin email o password")
            return Response(
                {'error': 'Email y contraseña son requeridos'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Buscar usuario por email (username puede ser email)
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            logger.warning(f"Intento de login con email no existente: {email}")
            return Response(
                {'error': 'Credenciales inválidas'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        # Autenticar usuario
        user = authenticate(username=user.username, password=password)
        
        if user is None:
            logger.warning(f"Intento de login con contraseña incorrecta para: {email}")
            return Response(
                {'error': 'Credenciales inválidas'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        # Generar tokens JWT
        refresh = RefreshToken.for_user(user)
        
        logger.info(f"Login exitoso para usuario: {user.email}")
        
        return Response({
            'token': str(refresh.access_token),
            'refresh': str(refresh),
            'user': {
                'id': user.id,
                'email': user.email,
                'username': user.username,
                'name': user.get_full_name() or user.username,
                'is_staff': user.is_staff,
                'is_superuser': user.is_superuser,
            }
        }, status=status.HTTP_200_OK)

    except Exception as e:
        logger.error(f"Error en login: {str(e)}")
        return Response(
            {'error': 'Error al procesar el login'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

