from django.core.management.base import BaseCommand
from django.core.exceptions import ValidationError
from django.db import models
from app_biblioteca.models import Libro, Socio, Reserva
from app_biblioteca.services import realizar_reserva

class Command(BaseCommand):
    

    def handle(self, *args, **options):
        while True:
            self.stdout.write("\n=== MENÚ PRINCIPAL BIBLIOTECA 2026 by Raul Correa ===")
            self.stdout.write("1. Dar de alta un Libro")
            self.stdout.write("2. Dar de alta un Socio")
            self.stdout.write("3. Buscar y Listar Libros")
            self.stdout.write("4. Realizar una Reserva")
            self.stdout.write("5. Retirar un Libro (Cambiar a Retirada)")
            self.stdout.write("6. Devolver un Libro (Finalizar Reserva)")
            self.stdout.write("7. Cancelar una Reserva")
            self.stdout.write("8. Listar Reservas por Socio")
            self.stdout.write("9. Salir")
            
            opcion = input("Seleccione una opción (1-9): ").strip()

            match opcion:
                case "1":
                    self.alta_libro()
                case "2":
                    self.alta_socio()
                case "3":
                    self.buscar_libros()
                case "4":
                    self.nueva_reserva()
                case "5":
                    self.retirar_libro()
                case "6":
                    self.devolver_libro()
                case "7":
                    self.cancelar_reserva()
                case "8":
                    self.listar_reservas_socio()
                case "9":
                    self.stdout.write(self.style.SUCCESS("¡Hasta luego! Gracias por usar el sistema."))
                    break
                case _:
                    self.stdout.write(self.style.ERROR("Opción no válida. Intente nuevamente."))

    def alta_libro(self):
        self.stdout.write("\n--- ALTA DE LIBRO ---")
        isbn = input("ISBN (13 dígitos): ").strip()
        if Libro.objects.filter(isbn=isbn).exists():
            self.stdout.write(self.style.ERROR("Error: Ya existe un libro registrado con ese ISBN."))
            return

        titulo = input("Título: ").strip()
        autor = input("Autor: ").strip()
        try:
            anio = int(input("Año de publicación: "))
            cant_total = int(input("Cantidad total de ejemplares: "))
        except ValueError:
            self.stdout.write(self.style.ERROR("Error: El año y las cantidades deben ser números enteros."))
            return

        libro = Libro.objects.create(
            isbn=isbn, titulo=titulo, autor=autor, 
            anio_publicacion=anio, cantidad_total=cant_total, cantidad_disponible=cant_total
        )
        self.stdout.write(self.style.SUCCESS(f"Libro guardado con éxito: {libro}"))

    def alta_socio(self):
        self.stdout.write("\n--- ALTA DE SOCIO ---")
        try:
            num_socio = int(input("Número de socio único: "))
        except ValueError:
            self.stdout.write(self.style.ERROR("Error: El número de socio debe ser entero."))
            return

        if Socio.objects.filter(numero_socio=num_socio).exists():
            self.stdout.write(self.style.ERROR("Error: Ya existe un socio con ese número."))
            return

        dni = input("DNI: ").strip()
        if Socio.objects.filter(dni=dni).exists():
            self.stdout.write(self.style.ERROR("Error: Ya existe un socio registrado con ese DNI."))
            return

        nombre = input("Nombre: ").strip()
        apellido = input("Apellido: ").strip()
        email = input("Email: ").strip()

        socio = Socio.objects.create(
            numero_socio=num_socio, nombre=nombre, apellido=apellido, dni=dni, email=email
        )
        self.stdout.write(self.style.SUCCESS(f"Socio registrado con éxito: {socio.nombre_completo}"))

    def buscar_libros(self):
        self.stdout.write("\n--- BUSCAR Y LISTAR LIBROS ---")
        termino = input("Ingrese término de búsqueda (ISBN, Título o Autor) o presione Enter para listar todos: ").strip()
        
        if termino:
            libros = Libro.objects.filter(
                models.Q(isbn__icontains=termino) | 
                models.Q(titulo__icontains=termino) | 
                models.Q(autor__icontains=termino)
            )
        else:
            libros = Libro.objects.all()

        if not libros.exists():
            self.stdout.write("No se encontraron libros.")
            return

        for l in libros:
            estado_disp = "Disponible" if l.esta_disponible else "Agotado"
            self.stdout.write(f"- [{l.isbn}] {l.titulo} de {l.autor} ({l.cantidad_disponible}/{l.cantidad_total} ejemplares) -> {estado_disp}")

    def nueva_reserva(self):
        self.stdout.write("\n--- REALIZAR UNA RESERVA ---")
        try:
            num_socio = int(input("Número de socio: "))
            socio = Socio.objects.get(numero_socio=num_socio)
        except (ValueError, Socio.DoesNotExist):
            self.stdout.write(self.style.ERROR("Socio no encontrado o número no válido."))
            return

        isbn = input("ISBN del libro a reservar: ").strip()
        try:
            libro = Libro.objects.get(isbn=isbn)
        except Libro.DoesNotExist:
            self.stdout.write(self.style.ERROR("Libro no encontrado."))
            return

        try:
            reserva = realizar_reserva(socio, libro)
            self.stdout.write(self.style.SUCCESS(f"Reserva creada con éxito ID: {reserva.id}. Estado: {reserva.estado}"))
        except ValidationError as e:
            self.stdout.write(self.style.ERROR(f"No se pudo reservar: {e.message}"))

    def retirar_libro(self):
        self.stdout.write("\n--- RETIRAR LIBRO (CAMBIAR A RETIRADA) ---")
        try:
            res_id = int(input("Ingrese el ID de la reserva: "))
            reserva = Reserva.objects.get(id=res_id)
            reserva.retirar()
            self.stdout.write(self.style.SUCCESS(f"¡Libro retirado! Estado de la reserva actualizado a: {reserva.estado}"))
        except (ValueError, Reserva.DoesNotExist):
            self.stdout.write(self.style.ERROR("Reserva no encontrada."))
        except ValidationError as e:
            self.stdout.write(self.style.ERROR(e.message))

    def devolver_libro(self):
        self.stdout.write("\n--- DEVOLVER LIBRO (FINALIZAR RESERVA) ---")
        try:
            res_id = int(input("Ingrese el ID de la reserva: "))
            reserva = Reserva.objects.get(id=res_id)
            reserva.finalizar()
            self.stdout.write(self.style.SUCCESS(f"¡Libro devuelto! Estado de la reserva actualizado a: {reserva.estado}"))
        except (ValueError, Reserva.DoesNotExist):
            self.stdout.write(self.style.ERROR("Reserva no encontrada."))
        except ValidationError as e:
            self.stdout.write(self.style.ERROR(e.message))

    def cancelar_reserva(self):
        self.stdout.write("\n--- CANCELAR RESERVA ---")
        try:
            res_id = int(input("Ingrese el ID de la reserva: "))
            reserva = Reserva.objects.get(id=res_id)
            reserva.cancelar()
            self.stdout.write(self.style.SUCCESS(f"Reserva cancelada con éxito. Stock devuelto."))
        except (ValueError, Reserva.DoesNotExist):
            self.stdout.write(self.style.ERROR("Reserva no encontrada."))
        except ValidationError as e:
            self.stdout.write(self.style.ERROR(e.message))

    def listar_reservas_socio(self):
        self.stdout.write("\n--- RESERVAS POR SOCIO ---")
        try:
            num_socio = int(input("Número de socio: "))
            socio = Socio.objects.get(numero_socio=num_socio)
        except (ValueError, Socio.DoesNotExist):
            self.stdout.write(self.style.ERROR("Socio no encontrado."))
            return

        reservas = Reserva.objects.filter(socio=socio)
        if not reservas.exists():
            self.stdout.write(f"El socio {socio.nombre_completo} no registra reservas.")
            return

        self.stdout.write(f"Historial de reservas de {socio.nombre_completo}:")
        for r in reservas:
            self.stdout.write(f"- ID: {r.id} | Libro: {r.libro.titulo} | Estado: {r.estado} | Fecha: {r.fecha_reserva.strftime('%d/%m/%Y %H:%M')}")

