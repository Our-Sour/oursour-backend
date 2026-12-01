from rest_framework import serializers
from .models import Ingrediente, Producto, Receta, Usuario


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

        validated_data.pop("rol", None)
        validated_data["email"] = email
        validated_data["username"] = username

        return Usuario.objects.create_user(
            password=password,
            rol="consumidor",
            is_staff=False,
            is_superuser=False,
            **validated_data,
        )


class IngredienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ingrediente
        fields = "__all__"


class ProductoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Producto
        fields = "__all__"


class RecetaSerializer(serializers.ModelSerializer):
    productos_sugeridos_detalle = ProductoSerializer(
        source="productos_sugeridos", many=True, read_only=True
    )
    ingredientes_info = IngredienteSerializer(
        source="ingredientes", many=True, read_only=True
    )

    class Meta:
        model = Receta
        fields = (
            "id",
            "titulo",
            "tipo",
            "tiempo",
            "dificultad",
            "imagen_portada_url",
            "video_url",
            "color_fondo",
            "ingredientes_detalle",
            "pasos",
            "ingredientes",
            "ingredientes_info",
            "productos_sugeridos",
            "productos_sugeridos_detalle",
            "creada_en",
            "actualizada_en",
        )