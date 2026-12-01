from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    IngredienteViewSet,
    LoginView,
    PerfilActualView,
    ProductoViewSet,
    RecetaViewSet,
    RegistroView,
)

router = DefaultRouter()
router.register(r"ingredientes", IngredienteViewSet, basename="ingredientes")
router.register(r"productos", ProductoViewSet, basename="productos")
router.register(r"recetas", RecetaViewSet, basename="recetas")

urlpatterns = [
    path("auth/registro/", RegistroView.as_view(), name="auth-registro"),
    path("auth/login/", LoginView.as_view(), name="auth-login"),
    path("auth/refresh/", TokenRefreshView.as_view(), name="auth-refresh"),
    path("auth/me/", PerfilActualView.as_view(), name="auth-me"),
    path("", include(router.urls)),
]