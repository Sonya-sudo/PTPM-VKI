"""Интерфейс сторонней зависимости + имитация отправки на сервер."""

from abc import ABC, abstractmethod


class Notifier(ABC):
    """Абстрактный интерфейс отправки данных сторонней зависимости."""

    @abstractmethod
    def send(self, message: str) -> bool:
        """Отправить сообщение. Вернуть True при успехе."""
        ...


class ConsoleNotifier(Notifier):
    """Имитация отправки: складывает сообщения в список + печатает в консоль."""

    def __init__(self):
        self.sent_messages = []

    def send(self, message: str) -> bool:
        self.sent_messages.append(message)
        print(f"[ИМИТАЦИЯ ОТПРАВКИ НА СЕРВЕР] {message}")
        return True