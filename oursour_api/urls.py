from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import LoginView, PerfilActualView, RegistroView

urlpatterns = [
    path("auth/registro/", RegistroView.as_view(), name="auth-registro"),
    path("auth/login/", LoginView.as_view(), name="auth-login"),
    path("auth/refresh/", TokenRefreshView.as_view(), name="auth-refresh"),
    path("auth/me/", PerfilActualView.as_view(), name="auth-me"),
]