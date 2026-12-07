import pytest

from book_catalog.catalog import Catalog
from book_catalog.errors import BookNotFoundError, DuplicateIdError, InvalidBookError
from book_catalog.models import Book


@pytest.fixture
def books():
    """Готовит три книги с разными номерами и жанрами для тестов каталога."""
    return (
        Book("Мастер и Маргарита", 1967, "0020", "Издательство", "Булгаков", "Роман"),
        Book("Капитанская дочка", 1836, "0017", "Издательство", "Пушкин", "Повесть"),
        Book("Белая гвардия", 1925, "0021", "Издательство", "Булгаков", "Роман"),
    )


@pytest.fixture
def catalog(books):
    """Создаёт каталог с книгами в заданном порядке."""
    result = Catalog()
    for book in books:
        result.add(book)
    return result


def test_catalog_adds_and_gets_book(books):
    """Проверяет, что по номеру возвращается добавленная книга."""
    catalog = Catalog()
    book = books[0]

    catalog.add(book)

    assert catalog.get(book.id) is book


def test_catalog_removes_book(catalog, books):
    """Проверяет, что удалённую книгу больше нельзя найти в каталоге."""
    removed = catalog.remove("0020")

    assert removed is books[0]
    assert "0020" not in catalog
    assert list(catalog) == list(books[1:])
    assert catalog.find_by_name("мастер") == []
    assert catalog.find_by_category("Роман") == [books[2]]


@pytest.mark.parametrize("method_name", ["get", "remove"])
def test_catalog_reports_unknown_id(catalog, method_name):
    """Проверяет ошибки получения и удаления по отсутствующему номеру."""
    method = getattr(catalog, method_name)

    with pytest.raises(BookNotFoundError, match="9999"):
        method("9999")


def test_catalog_rejects_duplicate_id_without_overwriting_book(catalog, books):
    """Проверяет, что попытка добавить дубликат сохраняет первую книгу."""
    duplicate = Book("Другая книга", 2000, "0020", "Издательство", "Автор", "Повесть")

    with pytest.raises(DuplicateIdError, match="0020"):
        catalog.add(duplicate)

    assert len(catalog) == 3
    assert catalog.get("0020") is books[0]


def test_catalog_rejects_values_other_than_books(catalog, books):
    """Проверяет отказ при добавлении объекта другого типа."""
    with pytest.raises(InvalidBookError):
        catalog.add("Книга без полей")

    assert list(catalog) == list(books)


def test_catalog_searches_by_genre(catalog, books):
    """Проверяет поиск нескольких книг одного жанра и пустой результат."""
    assert catalog.find_by_category("Роман") == [books[0], books[2]]
    assert catalog.find_by_category("Неизвестный жанр") == []


def test_catalog_searches_for_part_of_name_regardless_of_case(catalog, books):
    """Проверяет поиск по фрагменту названия с разным регистром."""
    assert catalog.find_by_name("МАСТЕР И") == [books[0]]
    assert catalog.find_by_name("дОчКа") == [books[1]]
    assert catalog.find_by_name("Несуществующая книга") == []


@pytest.mark.parametrize("method_name,query", [("find_by_category", "Роман"), ("find_by_name", "мастер")])
def test_search_results_can_be_cleared_without_changing_catalog(catalog, books, method_name, query):
    """Проверяет, что очистка результатов поиска не удаляет книги."""
    search = getattr(catalog, method_name)
    result = search(query)
    expected = result.copy()
    assert expected

    result.clear()

    assert search(query) == expected
    assert list(catalog) == list(books)


def test_catalog_supports_length_membership_and_repeatable_iteration(catalog):
    """Проверяет размер, наличие номера и порядок двух обходов."""
    assert len(catalog) == 3
    assert "0017" in catalog
    assert "9999" not in catalog

    expected_ids = ["0020", "0017", "0021"]
    assert [book.id for book in catalog] == expected_ids
    assert [book.id for book in catalog] == expected_ids
