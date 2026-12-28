from unittest.mock import patch
from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from .models import Libro, Reserva, Socio


class MenuTests(TestCase):
    """Prueban el sistema desde el menú, como lo usa una persona."""

    def setUp(self):
        self.libro = Libro.objects.create(
            isbn="9780000000001", titulo="Rayuela", autor="Cortázar",
            anio_publicacion=1963, cantidad_total=1, cantidad_disponible=1)
        self.socio = Socio.objects.create(
            numero_socio=1, nombre="Ana", apellido="Paz", dni="100", email="ana@example.com")

    def usar_menu(self, *entradas):
        salida = StringIO()
        with patch("builtins.input", side_effect=[*entradas, "9"]):
            call_command("biblioteca", stdout=salida)
        return salida.getvalue()

    def reservar(self):
        self.usar_menu("4", "1", self.libro.isbn)
        return Reserva.objects.get()

    def disponibles(self):
        self.libro.refresh_from_db()
        return self.libro.cantidad_disponible

    def test_reservar_descuenta_stock(self):
        self.assertEqual(self.reservar().estado, Reserva.PENDIENTE)
        self.assertEqual(self.disponibles(), 0)

    def test_sin_stock_no_reserva(self):
        self.reservar()
        self.assertIn("No hay ejemplares", self.usar_menu("4", "1", self.libro.isbn))
        self.assertEqual(Reserva.objects.count(), 1)

    def test_no_repite_reserva_activa(self):
        Libro.objects.update(cantidad_total=2, cantidad_disponible=2)
        self.reservar()
        self.assertIn("reserva activa", self.usar_menu("4", "1", self.libro.isbn))
        self.assertEqual(self.disponibles(), 1)

    def test_socio_inactivo_no_reserva(self):
        Socio.objects.update(activo=False)
        self.assertIn("inactivo", self.usar_menu("4", "1", self.libro.isbn))
        self.assertEqual(self.disponibles(), 1)

    def test_cancelar_devuelve_stock(self):
        reserva = self.reservar()
        self.usar_menu("7", str(reserva.id))
        reserva.refresh_from_db()
        self.assertEqual(reserva.estado, Reserva.CANCELADA)
        self.assertEqual(self.disponibles(), 1)

    def test_retirar_y_devolver(self):
        reserva = self.reservar()
        self.assertIn("no fue retirado", self.usar_menu("6", str(reserva.id)))
        self.usar_menu("5", str(reserva.id), "6", str(reserva.id))
        reserva.refresh_from_db()
        self.assertEqual(reserva.estado, Reserva.FINALIZADA)
        self.assertEqual(self.disponibles(), 1)

    def test_reserva_inexistente(self):
        for opcion in ("5", "6", "7"):
            self.assertIn("Reserva no encontrada", self.usar_menu(opcion, "999"))

    def test_altas_buscar_y_listar(self):
        self.usar_menu("1", "9780000000002", "Ficciones", "Borges", "1944", "3")
        self.usar_menu("2", "2", "200", "Luis", "Sosa", "luis@example.com")
        self.assertEqual(Libro.objects.get(isbn="9780000000002").cantidad_disponible, 3)
        self.assertTrue(Socio.objects.filter(numero_socio=2).exists())
        self.assertIn("Ficciones", self.usar_menu("3", "Borges"))
        self.reservar()
        self.assertIn("Rayuela", self.usar_menu("8", "1"))

    def test_altas_rechazan_datos_invalidos(self):
        salida = self.usar_menu("1", "9780000000003", "", "X", "2000", "-1")
        self.assertIn("Error en titulo", salida)
        self.assertIn("Error en cantidad_total", salida)
        self.assertIn("Error en email", self.usar_menu("2", "3", "300", "A", "B", "mal"))
        self.assertEqual((Libro.objects.count(), Socio.objects.count()), (1, 1))

    def test_reserva_fallida_no_pierde_stock(self):
        with patch.object(Reserva.objects, "create", side_effect=RuntimeError):
            with self.assertRaises(RuntimeError):
                self.reservar()
        self.assertEqual(self.disponibles(), 1)
