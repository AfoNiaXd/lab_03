from collections.abc import Iterator

from .errors import BookNotFoundError, DuplicateIdError, InvalidBookError
from .models import Book


class Catalog:
    """Хранит книги по инвентарным номерам в порядке добавления."""
    def __init__(self) -> None:
        """Создаёт пустой каталог с собственным словарём книг."""
        self._items: dict[str, Book] = {}

    def add(self, item: Book) -> None:
        """Добавляет книгу, если её инвентарный номер свободен."""
        if not isinstance(item, Book):
            raise InvalidBookError("В каталог можно добавить только книгу.")

        if item.id in self._items:
            raise DuplicateIdError(f"Книга с номером {item.id!r} уже есть в каталоге.")

        self._items[item.id] = item

    def get(self, item_id: str) -> Book:
        """Возвращает книгу по номеру или вызывает BookNotFoundError."""
        try:
            return self._items[item_id]
        except KeyError:
            raise BookNotFoundError(f"Книга с номером {item_id!r} не найдена.")

    def remove(self, item_id: str) -> Book:
        """Удаляет и возвращает книгу либо вызывает BookNotFoundError."""
        try:
            return self._items.pop(item_id)
        except KeyError:
            raise BookNotFoundError(f"Книга с номером {item_id!r} не найдена.")

    def find_by_category(self, category: str) -> list[Book]:
        """Возвращает новый список книг с указанным жанром."""
        result = []
        for book in self._items.values():
            if book.genre == category:
                result.append(book)
        return result

    def find_by_name(self, query: str) -> list[Book]:
        """Ищет книги по части названия без учёта регистра."""
        query = query.casefold()
        result = []
        for book in self._items.values():
            if query in book.name.casefold():
                result.append(book)
        return result

    def __len__(self) -> int:
        """Возвращает количество книг в каталоге."""
        return len(self._items)

    def __contains__(self, item_id: str) -> bool:
        """Проверяет, есть ли в каталоге такой инвентарный номер."""
        return item_id in self._items

    def __iter__(self) -> Iterator[Book]:
        """Возвращает итератор по книгам в порядке добавления."""
        return iter(self._items.values())

    def load(self, path) -> None:
        """Заменяет книги после успешной проверки всего файла."""
        # Модуль хранения сам импортирует Catalog, поэтому импортируем его здесь.
        from .storage import load_catalog

        loaded_catalog = load_catalog(path)
        self._items = loaded_catalog._items
