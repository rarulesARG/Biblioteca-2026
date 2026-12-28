"""Lo que comparten las pantallas de consola."""
from django.utils import translation


class Pantalla:
    def __init__(self, stdout, style):
        self.stdout = stdout
        self.style = style

    def mostrar(self, texto):
        self.stdout.write(texto)

    def exito(self, texto):
        self.stdout.write(self.style.SUCCESS(texto))

    def error(self, texto):
        self.stdout.write(self.style.ERROR(texto))

    def guardar(self, form):
        """Guarda un formulario válido; si no, muestra los errores y devuelve None."""
        with translation.override("es"):
            if form.is_valid():
                return form.save()
            for campo, errores in form.errors.items():
                for mensaje in errores:
                    self.error(f"Error en {campo}: {mensaje}")
        return None
