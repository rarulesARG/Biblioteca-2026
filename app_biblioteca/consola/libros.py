from django.db.models import Q

from ..forms import LibroForm
from ..models import Libro
from .base import Pantalla


class PantallaLibros(Pantalla):
    def alta(self):
        self.mostrar("\n--- ALTA DE LIBRO ---")
        isbn = input("ISBN (13 dígitos): ").strip()
        if Libro.objects.filter(isbn=isbn).exists():
            self.error("Error: Ya existe un libro registrado con ese ISBN.")
            return

        libro = self.guardar(LibroForm({
            "isbn": isbn,
            "titulo": input("Título: ").strip(),
            "autor": input("Autor: ").strip(),
            "anio_publicacion": input("Año de publicación: ").strip(),
            "cantidad_total": input("Cantidad total de ejemplares: ").strip(),
        }))
        if libro:
            self.exito(f"Libro guardado con éxito: {libro}")

    def buscar(self):
        self.mostrar("\n--- BUSCAR Y LISTAR LIBROS ---")
        termino = input("Ingrese término de búsqueda (ISBN, Título o Autor) o presione Enter para listar todos: ").strip()

        libros = Libro.objects.all()
        if termino:
            libros = libros.filter(
                Q(isbn__icontains=termino)
                | Q(titulo__icontains=termino)
                | Q(autor__icontains=termino))

        if not libros.exists():
            self.mostrar("No se encontraron libros.")
            return

        for libro in libros:
            estado = "Disponible" if libro.esta_disponible else "Agotado"
            self.mostrar(
                f"- [{libro.isbn}] {libro.titulo} de {libro.autor} "
                f"({libro.cantidad_disponible}/{libro.cantidad_total} ejemplares) -> {estado}")
