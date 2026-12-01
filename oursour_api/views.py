from rest_framework import status, viewsets
from rest_framework.permissions import AllowAny, BasePermission, IsAuthenticated, SAFE_METHODS
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Ingrediente, Producto, Receta, Usuario
from .serializers import (
    IngredienteSerializer,
    ProductoSerializer,
    RecetaSerializer,
    RegistroSerializer,
    UsuarioSerializer,
)


class EsAdministradorOLectura(BasePermission):
    """Permite GET a cualquiera, pero exige JWT con rol='admin' para modificar."""

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return bool(
            request.user
            and request.user.is_authenticated
            and getattr(request.user, "rol", "") == "admin"
        )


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


class IngredienteViewSet(viewsets.ModelViewSet):
    queryset = Ingrediente.objects.all().order_by("nombre")
    serializer_class = IngredienteSerializer
    permission_classes = [EsAdministradorOLectura]


class ProductoViewSet(viewsets.ModelViewSet):
    queryset = Producto.objects.filter(activo=True).order_by("id")
    serializer_class = ProductoSerializer
    permission_classes = [EsAdministradorOLectura]


class RecetaViewSet(viewsets.ModelViewSet):
    serializer_class = RecetaSerializer
    permission_classes = [EsAdministradorOLectura]

    def get_queryset(self):
        queryset = Receta.objects.all().order_by("-creada_en")
        # Permite filtrar desde Android: GET /api/recetas/?ingredientes=1,3
        ingredientes_param = self.request.query_params.get("ingredientes")
        if ingredientes_param:
            ids = [int(i) for i in ingredientes_param.split(",") if i.strip().isdigit()]
            if ids:
                queryset = queryset.filter(ingredientes__id__in=ids).distinct()
        return queryset