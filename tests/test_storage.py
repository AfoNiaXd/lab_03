import json
from dataclasses import asdict

import pytest

from book_catalog.catalog import Catalog
from book_catalog.errors import CorruptedFileError, UnsupportedFormatError
from book_catalog.models import Book
from book_catalog.storage import load_catalog, save_catalog


@pytest.fixture
def books():
    """Готовит две книги для проверки сохранения и загрузки."""
    return (
        Book("Мастер и Маргарита", 1967, "0020", "Издательство", "Булгаков", "Роман"),
        Book("Капитанская дочка", 1836, "0017", "Издательство", "Пушкин", "Повесть"),
    )


def test_save_and_load_preserve_version_all_fields_and_order(tmp_path, books):
    """Проверяет версию, поля и порядок книг после записи и чтения файла."""
    path = tmp_path / "книги каталога.json"
    catalog = Catalog()
    for book in books:
        catalog.add(book)

    save_catalog(catalog, path)

    document = json.loads(path.read_text(encoding="utf-8"))
    assert document["format_version"] == 1
    assert document["books"][1]["id"] == "0017"
    assert list(load_catalog(path)) == list(books)


def test_load_rejects_malformed_json(tmp_path):
    """Проверяет ошибку загрузки файла с оборванным JSON."""
    path = tmp_path / "broken.json"
    path.write_text('{"format_version": 1,', encoding="utf-8")

    with pytest.raises(CorruptedFileError):
        load_catalog(path)


def test_load_rejects_unsupported_version(tmp_path):
    """Проверяет отказ при загрузке неизвестной версии формата."""
    path = tmp_path / "future.json"
    path.write_text('{"format_version": 2, "books": []}', encoding="utf-8")

    with pytest.raises(UnsupportedFormatError, match="2"):
        load_catalog(path)


@pytest.mark.parametrize(
    "document",
    [[], {"books": []}, {"format_version": "1", "books": []},
     {"format_version": True, "books": []}, {"format_version": 1, "books": {}}],
)
def test_load_rejects_invalid_document_structure(tmp_path, document):
    """Проверяет отказ при неверной структуре корня, версии или списка книг."""
    path = tmp_path / "invalid.json"
    path.write_text(json.dumps(document), encoding="utf-8")

    with pytest.raises(CorruptedFileError):
        load_catalog(path)


def test_catalog_load_keeps_previous_books_on_error_in_second_record(tmp_path, books):
    """Проверяет, что ошибка во второй записи сохраняет старый каталог."""
    path = tmp_path / "partly broken.json"
    original_book = Book("Старая книга", 2000, "0001", "Издательство", "Автор", "Роман")
    catalog = Catalog()
    catalog.add(original_book)
    broken_book = asdict(books[1])
    broken_book["year"] = "1836"
    document = {"format_version": 1, "books": [asdict(books[0]), broken_book]}
    path.write_text(json.dumps(document), encoding="utf-8")

    with pytest.raises(CorruptedFileError, match="Запись №2"):
        catalog.load(path)

    assert list(catalog) == [original_book]
    assert catalog.get("0001") is original_book
    assert "0020" not in catalog


def test_catalog_load_replaces_previous_books_on_success(tmp_path, books):
    """Проверяет замену прежних книг содержимым корректного файла."""
    path = tmp_path / "books.json"
    current = Catalog()
    current.add(Book("Старая книга", 2000, "0001", "Издательство", "Автор", "Роман"))
    saved = Catalog()
    for book in books:
        saved.add(book)
    save_catalog(saved, path)

    current.load(path)

    assert list(current) == list(books)
    assert "0001" not in current
