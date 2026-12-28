from django.core.exceptions import ValidationError

from .. import services
from ..models import Libro, Reserva
from .base import Pantalla
from .socios import pedir_socio


class PantallaReservas(Pantalla):
    def nueva(self):
        self.mostrar("\n--- REALIZAR UNA RESERVA ---")
        socio = pedir_socio()
        if socio is None:
            self.error("Socio no encontrado o número no válido.")
            return
        try:
            libro = Libro.objects.get(isbn=input("ISBN del libro a reservar: ").strip())
        except Libro.DoesNotExist:
            self.error("Libro no encontrado.")
            return
        try:
            reserva = services.realizar_reserva(socio, libro)
        except ValidationError as e:
            self.error(f"No se pudo reservar: {e.message}")
            return
        self.exito(f"Reserva creada con éxito ID: {reserva.id}. Estado: {reserva.estado}")

    def retirar(self):
        self._cambiar_estado(
            "RETIRAR LIBRO (CAMBIAR A RETIRADA)", services.retirar_reserva,
            "¡Libro retirado! Estado de la reserva actualizado a: {estado}")

    def devolver(self):
        self._cambiar_estado(
            "DEVOLVER LIBRO (FINALIZAR RESERVA)", services.finalizar_reserva,
            "¡Libro devuelto! Estado de la reserva actualizado a: {estado}")

    def cancelar(self):
        self._cambiar_estado(
            "CANCELAR RESERVA", services.cancelar_reserva,
            "Reserva cancelada con éxito. Stock devuelto.")

    def _cambiar_estado(self, titulo, operacion, mensaje):
        self.mostrar(f"\n--- {titulo} ---")
        try:
            reserva = operacion(int(input("Ingrese el ID de la reserva: ")))
        except (ValueError, Reserva.DoesNotExist):
            self.error("Reserva no encontrada.")
        except ValidationError as e:
            self.error(e.message)
        else:
            self.exito(mensaje.format(estado=reserva.estado))

    def listar_por_socio(self):
        self.mostrar("\n--- RESERVAS POR SOCIO ---")
        socio = pedir_socio()
        if socio is None:
            self.error("Socio no encontrado.")
            return

        reservas = Reserva.objects.filter(socio=socio).select_related("libro")
        if not reservas:
            self.mostrar(f"El socio {socio.nombre_completo} no registra reservas.")
            return

        self.mostrar(f"Historial de reservas de {socio.nombre_completo}:")
        for r in reservas:
            self.mostrar(
                f"- ID: {r.id} | Libro: {r.libro.titulo} | Estado: {r.estado} "
                f"| Fecha: {r.fecha_reserva.strftime('%d/%m/%Y %H:%M')}")
