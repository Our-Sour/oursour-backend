from rest_framework import serializers
from .models import Usuario


class UsuarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Usuario
        fields = ("id", "username", "email", "rol", "rut", "direccion")
        read_only_fields = ("id", "rol")


class RegistroSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    username = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = Usuario
        fields = ("id", "username", "email", "password", "rol", "rut", "direccion")
        read_only_fields = ("id", "rol")

    def create(self, validated_data):
        email = validated_data["email"].strip().lower()
        username = validated_data.get("username") or email
        password = validated_data.pop("password")

        # Limpia campos protegidos y fuerza siempre el rol consumidor
        validated_data.pop("rol", None)
        validated_data["email"] = email
        validated_data["username"] = username

        usuario = Usuario.objects.create_user(
            password=password,
            rol="consumidor",
            is_staff=False,
            is_superuser=False,
            **validated_data,
        )
        return usuario