class CatalogError(Exception):
    """Общий тип ошибок, о которых каталог сообщает вызывающему коду."""


class InvalidBookError(CatalogError):
    """Данные книги не прошли проверку или в каталог передали другой объект."""


class DuplicateIdError(CatalogError):
    """Книга с таким инвентарным номером уже есть в каталоге."""


class BookNotFoundError(CatalogError):
    """В каталоге нет книги с указанным инвентарным номером."""


class UnsupportedFormatError(CatalogError):
    """Файл использует версию формата, которую программа не читает."""


class CorruptedFileError(CatalogError):
    """Файл содержит неверный JSON, структуру или данные книги."""
