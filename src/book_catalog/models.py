from dataclasses import dataclass

from .errors import InvalidBookError


@dataclass
class Book:
    """Карточка одного библиотечного экземпляра с инвентарным номером."""
    name: str
    year: int
    id: str
    publishing: str
    author: str
    genre: str

    def __post_init__(self) -> None:
        """Отклоняет пустые текстовые поля и значения неверного типа."""
        fields = (
            ("name", self.name),
            ("publishing", self.publishing),
            ("id", self.id),
            ("author", self.author),
            ("genre", self.genre)
        )

        for field_name, value in fields:
            if not isinstance(value, str) or not value.strip():
                raise InvalidBookError(f"{field_name}: нужна непустая строка.")

        if type(self.year) is not int:
            raise InvalidBookError("Год издания должен быть целым числом.")


if __name__ == "__main__":
    book = Book(
        name="DVA",
        year=1707,
        id="0017",
        publishing="TREE",
        author="Pushkin",
        genre="Animals",
    )
    print(book)