from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Usuario
from .serializers import RegistroSerializer, UsuarioSerializer


class RegistroView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegistroSerializer(data=request.data)
        if serializer.is_valid():
            usuario = serializer.save()
            refresh = RefreshToken.for_user(usuario)
            return Response(
                {
                    "mensaje": "Usuario registrado correctamente",
                    "access": str(refresh.access_token),
                    "refresh": str(refresh),
                    "usuario": UsuarioSerializer(usuario).data,
                },
                status=status.HTTP_201_CREATED,
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        correo = (request.data.get("email") or "").strip().lower()
        password = request.data.get("password") or ""

        if not correo or not password:
            return Response(
                {"error": "Debes ingresar correo y contraseña."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Busca por email (y permite username como respaldo para el superusuario)
        usuario = (
            Usuario.objects.filter(email=correo).first()
            or Usuario.objects.filter(username=correo).first()
        )

        if usuario is None or not usuario.check_password(password):
            return Response(
                {"error": "Credenciales inválidas."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        refresh = RefreshToken.for_user(usuario)
        return Response(
            {
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "usuario": UsuarioSerializer(usuario).data,
            },
            status=status.HTTP_200_OK,
        )


class PerfilActualView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UsuarioSerializer(request.user).data, status=status.HTTP_200_OK)    