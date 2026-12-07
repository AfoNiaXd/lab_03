import json
from dataclasses import asdict

from .catalog import Catalog
from .errors import (
    CorruptedFileError,
    DuplicateIdError,
    InvalidBookError,
    UnsupportedFormatError,
)
from .models import Book

FORMAT_VERSION = 1


def save_catalog(catalog, path):
    """Записывает книги и версию формата в JSON-файл по указанному пути."""
    books = []
    for book in catalog:
        books.append(asdict(book))
    with open(path, "w", encoding="utf-8") as file:
        json.dump(
            {"format_version": FORMAT_VERSION, "books": books},
            file,
            ensure_ascii=False,
            indent=2,
        )


def load_catalog(path) -> Catalog:
    """Читает и проверяет JSON, затем возвращает новый каталог."""
    with open(path, "r", encoding="utf-8") as file:
        try:
            data = json.load(file)
        except json.JSONDecodeError as exc:
            raise CorruptedFileError(
                f"Некорректный JSON: строка {exc.lineno}, столбец {exc.colno}."
            ) from exc
        except UnicodeDecodeError as exc:
            raise CorruptedFileError("Файл должен быть в кодировке UTF-8.") from exc

    if not isinstance(data, dict):
        raise CorruptedFileError("Корень JSON должен быть объектом.")

    version = data.get("format_version")
    # True в Python сравнивается с 1, но логическое значение версией быть не может.
    if type(version) is not int:
        raise CorruptedFileError("Поле format_version должно содержать целое число.")

    if version != FORMAT_VERSION:
        raise UnsupportedFormatError(f"Версия формата {version} не поддерживается.")

    books = data.get("books")
    if not isinstance(books, list):
        raise CorruptedFileError("Поле books должно содержать список книг.")

    catalog = Catalog()
    for record_number, book_data in enumerate(books, start=1):
        if not isinstance(book_data, dict):
            raise CorruptedFileError(f"Запись №{record_number}: ожидается объект с полями книги.")

        try:
            catalog.add(Book(**book_data))
        except TypeError as exc:
            raise CorruptedFileError(f"Запись №{record_number}: неверный набор полей книги.") from exc
        except (InvalidBookError, DuplicateIdError) as exc:
            raise CorruptedFileError(f"Запись №{record_number}: {exc}") from exc

    return catalog