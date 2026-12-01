from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (
    DetallePedido,
    Ingrediente,
    ItemCarrito,
    Notificacion,
    Pedido,
    Producto,
    Receta,
    RecetaFavorita,
    Usuario,
)


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    list_display = ("username", "email", "rol", "rut", "is_staff")
    fieldsets = UserAdmin.fieldsets + (
        ("Datos Our Sour", {"fields": ("rol", "rut", "direccion")}),
    )


@admin.register(Ingrediente)
class IngredienteAdmin(admin.ModelAdmin):
    list_display = ("id", "nombre", "categoria")
    list_filter = ("categoria",)
    search_fields = ("nombre",)


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ("id", "nombre", "precio", "stock", "activo")
    list_filter = ("activo",)
    search_fields = ("nombre",)


@admin.register(Receta)
class RecetaAdmin(admin.ModelAdmin):
    list_display = ("id", "titulo", "tipo", "tiempo", "dificultad")
    list_filter = ("tipo", "dificultad")
    search_fields = ("titulo",)
    filter_horizontal = ("ingredientes", "productos_sugeridos")


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ("id", "cliente", "total", "estado", "metodo_pago", "fecha")
    list_filter = ("estado", "metodo_pago")
    search_fields = ("cliente", "rut")


admin.site.register(ItemCarrito)
admin.site.register(DetallePedido)
admin.site.register(RecetaFavorita)
admin.site.register(Notificacion)