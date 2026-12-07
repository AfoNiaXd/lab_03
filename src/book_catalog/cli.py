from .catalog import Catalog
from .errors import CatalogError
from .models import Book
from .storage import save_catalog


def add_book(catalog: Catalog) -> None:
    """Запрашивает данные одной книги и добавляет её в открытый каталог."""
    inventory_id = input("Инвентарный номер: ")
    name = input("Название: ")
    genre = input("Жанр: ")
    year = int(input("Год издания: "))
    author = input("Автор: ")
    publishing = input("Издательство: ")

    book = Book(
        id=inventory_id,
        name=name,
        genre=genre,
        year=year,
        author=author,
        publishing=publishing,
    )
    catalog.add(book)
    print("Книга добавлена.")

def run_cli() -> None:
    """Принимает команды для одного каталога до команды exit."""
    catalog = Catalog()

    while True:
        command = input("books> ").strip()

        if command == "exit":
            break

        if command == "list":
            for book in catalog:
                print(f"{book.id} - {book.name}")

        if command == "add":
            try:
                add_book(catalog)
            except ValueError:
                print("Год издания должен быть целым числом.")
            except CatalogError as exc:
                print(exc)

        # Делим один раз, чтобы сохранить пробелы в названии книги или пути к файлу.
        parts = command.split(maxsplit=1)
        if parts and parts[0] == "find-name":
            if len(parts) == 1:
                print("Использование: find-name НАЗВАНИЕ")
            else:
                for book in catalog.find_by_name(parts[1]):
                    print(f"{book.id} - {book.name}")

        if parts and parts[0] == "save":
            if len(parts) == 1:
                print("Использование: save ПУТЬ")
            else:
                try:
                    save_catalog(catalog, parts[1])
                    print("Каталог сохранён")
                except OSError as exc:
                    print(f"Не удалось сохранить каталог: {exc}")

        if parts and parts[0] == "load":
            if len(parts) == 1:
                print("Использование: load ПУТЬ")
            else:
                try:
                    catalog.load(parts[1])
                    print("Каталог загружен")
                except (OSError, CatalogError) as exc:
                    print(f"Не удалось загрузить каталог: {exc}")

