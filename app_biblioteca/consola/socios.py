from ..forms import SocioForm
from ..models import Socio
from .base import Pantalla


def pedir_socio():
    """Devuelve el socio ingresado, o None si el número no es válido o no existe."""
    try:
        return Socio.objects.get(numero_socio=int(input("Número de socio: ")))
    except (ValueError, Socio.DoesNotExist):
        return None


class PantallaSocios(Pantalla):
    def alta(self):
        self.mostrar("\n--- ALTA DE SOCIO ---")
        try:
            numero = int(input("Número de socio único: "))
        except ValueError:
            self.error("Error: El número de socio debe ser entero.")
            return
        if Socio.objects.filter(numero_socio=numero).exists():
            self.error("Error: Ya existe un socio con ese número.")
            return

        dni = input("DNI: ").strip()
        if Socio.objects.filter(dni=dni).exists():
            self.error("Error: Ya existe un socio registrado con ese DNI.")
            return

        socio = self.guardar(SocioForm({
            "numero_socio": numero,
            "dni": dni,
            "nombre": input("Nombre: ").strip(),
            "apellido": input("Apellido: ").strip(),
            "email": input("Email: ").strip(),
        }))
        if socio:
            self.exito(f"Socio registrado con éxito: {socio.nombre_completo}")
