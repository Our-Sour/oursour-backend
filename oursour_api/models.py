from django.contrib.auth.models import AbstractUser
from django.db import models


class Usuario(AbstractUser):
    """
    Reemplaza al User por defecto de Django.
    Cubre LoginViewModel (Usuario) y PerfilViewModel (UsuarioPerfil).
    """
    ROL_CHOICES = [
        ("consumidor", "Consumidor"),
        ("admin", "Administrador"),
    ]

    email = models.EmailField(unique=True)
    rol = models.CharField(max_length=20, choices=ROL_CHOICES, default="consumidor")
    rut = models.CharField(max_length=20, blank=True, default="")
    direccion = models.CharField(max_length=255, blank=True, default="")
    creado_en = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.username} ({self.rol})"


class Ingrediente(models.Model):
    """
    Cubre IngredientsViewModel (IngredienteItem).
    Categorías alineadas al negocio: Destilados, Frutas, Jugos, Licores.
    """
    CATEGORIA_CHOICES = [
        ("Destilados", "Destilados"),
        ("Frutas", "Frutas"),
        ("Jugos", "Jugos"),
        ("Licores", "Licores"),
        ("Otros", "Otros"),
    ]

    nombre = models.CharField(max_length=100, unique=True)
    categoria = models.CharField(max_length=50, choices=CATEGORIA_CHOICES, default="Otros")
    imagen_url = models.URLField(max_length=500, blank=True, null=True)
    creado_en = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nombre} ({self.categoria})"


class Producto(models.Model):
    """
    Cubre ProductosViewModel (Producto) y AdminProductoRepository (ProductoAdmin).
    Usa URLs de imágenes reales en lugar de emojis.
    """
    nombre = models.CharField(max_length=150)
    descripcion = models.TextField(blank=True, default="")
    precio = models.PositiveIntegerField()  # CLP
    stock = models.PositiveIntegerField(default=0)
    imagen_principal = models.URLField(max_length=500, blank=True, null=True)
    imagenes_url = models.JSONField(default=list, blank=True)  # Lista de URLs como en ProductoAdmin
    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.nombre} - ${self.precio}"


class Receta(models.Model):
    """
    Cubre FeedViewModel (Receta), AdminRecetaRepository (RecetaAdmin)
    y VerRecetaViewModel (DetalleReceta).
    """
    TIPO_CHOICES = [
        ("Cóctel", "Cóctel"),
        ("Mocktail", "Mocktail"),
    ]
    DIFICULTAD_CHOICES = [
        ("Fácil", "Fácil"),
        ("Media", "Media"),
        ("Difícil", "Difícil"),
    ]

    titulo = models.CharField(max_length=150)
    tipo = models.CharField(max_length=30, choices=TIPO_CHOICES, default="Cóctel")
    tiempo = models.CharField(max_length=30, default="5 min")
    dificultad = models.CharField(max_length=20, choices=DIFICULTAD_CHOICES, default="Fácil")
    imagen_portada_url = models.URLField(max_length=500, blank=True, null=True)
    video_url = models.URLField(max_length=500, blank=True, null=True)
    color_fondo = models.BigIntegerField(default=0xFFFFF7F0)

    # Detalle de preparación (DetalleReceta)
    ingredientes_texto = models.TextField(blank=True, default="")
    pasos = models.JSONField(default=list, blank=True)  # Ej: ["Enfría la coctelera.", "Agita y sirve."]

    # Relaciones para filtrado por ingredientes (RF02/RF03) y compra directa (RF04)
    ingredientes = models.ManyToManyField(Ingrediente, blank=True, related_name="recetas")
    productos_sugeridos = models.ManyToManyField(Producto, blank=True, related_name="recetas")

    creada_en = models.DateTimeField(auto_now_add=True)
    actualizada_en = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.titulo} ({self.tipo})"


class ItemCarrito(models.Model):
    """
    Cubre CarritoViewModel (ItemCarrito) persistido por usuario en BD.
    """
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name="items_carrito")
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, related_name="en_carritos")
    cantidad = models.PositiveIntegerField(default=1)
    agregado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("usuario", "producto")

    def __str__(self):
        return f"{self.usuario.username} - {self.producto.nombre} x{self.cantidad}"


class Pedido(models.Model):
    """
    Cubre AdminPedidoRepository (PedidoAdmin) y PerfilViewModel (PedidoCliente).
    """
    ESTADO_CHOICES = [
        ("En preparación", "En preparación"),
        ("Solicitado", "Solicitado"),
        ("En camino", "En camino"),
        ("Entregado", "Entregado"),
    ]
    METODO_PAGO_CHOICES = [
        ("Tarjeta de Crédito", "Tarjeta de Crédito"),
        ("Tarjeta de Débito", "Tarjeta de Débito"),
        ("Transferencia", "Transferencia"),
        ("Efectivo", "Efectivo"),
    ]

    usuario = models.ForeignKey(
        Usuario, on_delete=models.SET_NULL, null=True, blank=True, related_name="pedidos"
    )
    cliente = models.CharField(max_length=150)
    rut = models.CharField(max_length=20, blank=True, default="")
    direccion = models.CharField(max_length=255, blank=True, default="")
    metodo_pago = models.CharField(max_length=50, choices=METODO_PAGO_CHOICES, default="Transferencia")
    subtotal = models.PositiveIntegerField(default=0)
    envio = models.PositiveIntegerField(default=2990)
    total = models.PositiveIntegerField(default=0)
    estado = models.CharField(max_length=30, choices=ESTADO_CHOICES, default="Solicitado")
    fecha = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Pedido #{self.id} - {self.cliente} ({self.estado})"


class DetallePedido(models.Model):
    """
    Guarda qué productos y cantidades se compraron dentro de cada Pedido.
    """
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name="detalles")
    producto = models.ForeignKey(Producto, on_delete=models.SET_NULL, null=True, related_name="detalles_pedido")
    nombre_producto = models.CharField(max_length=150)  # Snapshot del nombre al momento de comprar
    precio_unitario = models.PositiveIntegerField()     # Snapshot del precio al momento de comprar
    cantidad = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"Pedido #{self.pedido_id} - {self.nombre_producto} x{self.cantidad}"


class RecetaFavorita(models.Model):
    """
    Cubre FavoritosViewModel (RecetaFavorita) - RF06.
    """
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name="favoritos")
    receta = models.ForeignKey(Receta, on_delete=models.CASCADE, related_name="favoritos")
    guardada_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("usuario", "receta")

    def __str__(self):
        return f"{self.usuario.username} ♥ {self.receta.titulo}"


class Notificacion(models.Model):
    """
    Cubre NotificacionesViewModel (Notificacion).
    """
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name="notificaciones")
    pedido = models.ForeignKey(
        Pedido, on_delete=models.SET_NULL, null=True, blank=True, related_name="notificaciones"
    )
    titulo = models.CharField(max_length=120)
    mensaje = models.TextField()
    leida = models.BooleanField(default=False)
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.titulo} -> {self.usuario.username}"