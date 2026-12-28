from django.db import models


from django.core.exceptions import ValidationError

class Libro(models.Model):
    isbn = models.CharField(max_length=13, unique=True)
    titulo = models.CharField(max_length=200)
    autor = models.CharField(max_length=150)
    anio_publicacion = models.PositiveIntegerField()
    cantidad_total = models.PositiveIntegerField(default=1)
    cantidad_disponible = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.titulo} - {self.autor}"

    @property
    def esta_disponible(self):
        return self.cantidad_disponible > 0

    def reservar_ejemplar(self):
        if not self.esta_disponible:
            raise ValidationError("No hay ejemplares disponibles.")
        self.cantidad_disponible -= 1
        self.save()

    def liberar_ejemplar(self):
        if self.cantidad_disponible >= self.cantidad_total:
            raise ValidationError("No se pueden devolver más ejemplares de los existentes.")
        self.cantidad_disponible += 1
        self.save()


class Socio(models.Model):
    numero_socio = models.PositiveIntegerField(unique=True)
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)
    dni = models.CharField(max_length=15, unique=True)
    email = models.EmailField()
    activo = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.nombre} {self.apellido}"

    @property
    def puede_reservar(self):
        return self.activo

    @property
    def nombre_completo(self):
        return f"{self.nombre} {self.apellido}"


class Reserva(models.Model):
    PENDIENTE = "PENDIENTE"
    RETIRADA = "RETIRADA"
    CANCELADA = "CANCELADA"
    FINALIZADA = "FINALIZADA"
    
    ESTADOS = [
        (PENDIENTE, "Pendiente"),
        (RETIRADA, "Retirada"),
        (CANCELADA, "Cancelada"),
        (FINALIZADA, "Finalizada"),
    ]

    socio = models.ForeignKey(Socio, on_delete=models.PROTECT)
    libro = models.ForeignKey(Libro, on_delete=models.PROTECT)
    fecha_reserva = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(max_length=20, choices=ESTADOS, default=PENDIENTE)

    def __str__(self):
        return f"Reserva de {self.libro.titulo} para {self.socio.nombre_completo} ({self.estado})"

    @property
    def es_pendiente(self):
        return self.estado == self.PENDIENTE

    @property
    def es_retirada(self):
        return self.estado == self.RETIRADA

    def cancelar(self):
        if not self.es_pendiente:
            raise ValidationError("Solo se pueden cancelar reservas pendientes.")
        self.libro.liberar_ejemplar()
        self.estado = self.CANCELADA
        self.save()

    def retirar(self):
        if not self.es_pendiente:
            raise ValidationError("La reserva no se encuentra pendiente.")
        self.estado = self.RETIRADA
        self.save()

    def finalizar(self):
        if not self.es_retirada:
            raise ValidationError("El libro no fue retirado.")
        self.libro.liberar_ejemplar()
        self.estado = self.FINALIZADA
        self.save()

