from django.core.exceptions import ValidationError
from .models import Reserva

   
def realizar_reserva(socio, libro):
    if not socio.puede_reservar:
        raise ValidationError("El socio está inactivo y no puede reservar.")
        
    if not libro.esta_disponible:
        raise ValidationError("No hay ejemplares disponibles.")
        
    reserva_activa = Reserva.objects.filter(
        socio=socio, 
        libro=libro, 
        estado__in=[Reserva.PENDIENTE, Reserva.RETIRADA]
    ).exists()
    
    if reserva_activa:
        raise ValidationError("El socio ya tiene una reserva activa de este libro.")
        
    # Ejecución lineal y directa para un solo usuario
    libro.reservar_ejemplar()
    reserva = Reserva.objects.create(socio=socio, libro=libro)
    
    return reserva
