"""Интерфейс взаимодействия с пользователем + консольная реализация."""

from abc import ABC, abstractmethod


class UserIO(ABC):
    """Абстрактный интерфейс получения данных от пользователя."""

    @abstractmethod
    def get_expression(self) -> str:
        """Получить от пользователя арифметическое выражение."""
        ...


class ConsoleUserIO(UserIO):
    """Консольная реализация: чтение через input()."""

    def get_expression(self) -> str:
        return input("Введите выражение (например, 2+3): ").strip()