import pytest

from book_catalog.errors import InvalidBookError
from book_catalog.models import Book


def test_book_preserves_leading_zeros_in_id():
    """Проверяет, что номер 0017 хранится целиком."""
    book = Book(
        name="Капитанская дочка",
        year=1836,
        id="0017",
        publishing="Издательство",
        author="Александр Пушкин",
        genre="Повесть",
    )

    assert book.id == "0017"


def test_book_rejects_whitespace_only_name():
    """Проверяет, что пробелы не считаются названием книги."""
    with pytest.raises(InvalidBookError, match="name"):
        Book(
            name="   ",
            year=1836,
            id="0017",
            publishing="Издательство",
            author="Александр Пушкин",
            genre="Повесть",
        )


@pytest.mark.parametrize(
    "field,value",
    [
        ("name", 17),
        ("id", "   "),
        ("id", 17),
        ("genre", ""),
        ("author", "   "),
        ("publishing", "   "),
        ("year", "1836"),
        ("year", True),
    ],
)
def test_book_rejects_invalid_fields(field, value):
    """По очереди проверяет неверные значения разных полей книги."""
    fields = {
        "name": "Капитанская дочка",
        "year": 1836,
        "id": "0017",
        "publishing": "Издательство",
        "author": "Александр Пушкин",
        "genre": "Повесть",
    }
    fields[field] = value

    with pytest.raises(InvalidBookError):
        Book(**fields)
