"""Casos de uso de la biblioteca (GRASP Controlador).

Cada operación corre en una transacción: el stock y la reserva
se guardan juntos o no se guarda ninguno.
"""
from django.core.exceptions import ValidationError
from django.db import transaction

from .models import Libro, Reserva


@transaction.atomic
def realizar_reserva(socio, libro):
    if not socio.puede_reservar:
        raise ValidationError("El socio está inactivo y no puede reservar.")

    libro = Libro.objects.select_for_update().get(pk=libro.pk)
    if not libro.esta_disponible:
        raise ValidationError("No hay ejemplares disponibles.")

    if Reserva.objects.filter(
        socio=socio, libro=libro, estado__in=[Reserva.PENDIENTE, Reserva.RETIRADA]
    ).exists():
        raise ValidationError("El socio ya tiene una reserva activa de este libro.")

    libro.reservar_ejemplar()
    return Reserva.objects.create(socio=socio, libro=libro)


def _buscar_para_modificar(reserva_id):
    return Reserva.objects.select_for_update().get(pk=reserva_id)


@transaction.atomic
def retirar_reserva(reserva_id):
    reserva = _buscar_para_modificar(reserva_id)
    reserva.retirar()
    return reserva


@transaction.atomic
def finalizar_reserva(reserva_id):
    reserva = _buscar_para_modificar(reserva_id)
    reserva.finalizar()
    return reserva


@transaction.atomic
def cancelar_reserva(reserva_id):
    reserva = _buscar_para_modificar(reserva_id)
    reserva.cancelar()
    return reserva
