from django.core.management.base import BaseCommand

from app_biblioteca.consola.libros import PantallaLibros
from app_biblioteca.consola.reservas import PantallaReservas
from app_biblioteca.consola.socios import PantallaSocios

SALIR = "9"


class Command(BaseCommand):
    help = "Menú de la biblioteca."

    def handle(self, *args, **options):
        libros = PantallaLibros(self.stdout, self.style)
        socios = PantallaSocios(self.stdout, self.style)
        reservas = PantallaReservas(self.stdout, self.style)

        # Para agregar una función, se suma una entrada acá.
        opciones = {
            "1": ("Dar de alta un Libro", libros.alta),
            "2": ("Dar de alta un Socio", socios.alta),
            "3": ("Buscar y Listar Libros", libros.buscar),
            "4": ("Realizar una Reserva", reservas.nueva),
            "5": ("Retirar un Libro (Cambiar a Retirada)", reservas.retirar),
            "6": ("Devolver un Libro (Finalizar Reserva)", reservas.devolver),
            "7": ("Cancelar una Reserva", reservas.cancelar),
            "8": ("Listar Reservas por Socio", reservas.listar_por_socio),
        }

        while True:
            self.stdout.write("\n=== MENÚ PRINCIPAL BIBLIOTECA 2026 by Raul Correa ===")
            for clave, (texto, _) in opciones.items():
                self.stdout.write(f"{clave}. {texto}")
            self.stdout.write(f"{SALIR}. Salir")

            opcion = input(f"Seleccione una opción (1-{SALIR}): ").strip()
            if opcion == SALIR:
                self.stdout.write(self.style.SUCCESS("¡Hasta luego! Gracias por usar el sistema."))
                break
            if opcion in opciones:
                _, accion = opciones[opcion]
                accion()
            else:
                self.stdout.write(self.style.ERROR("Opción no válida. Intente nuevamente."))
