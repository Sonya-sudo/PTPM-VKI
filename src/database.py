"""Класс работы с БД SQLite: хранение истории вычислений."""

import sqlite3


class Database:
    """Хранит результаты вычислений. Ключ — строка выражения."""

    def __init__(self, db_path: str = ":memory:"):
        self.conn = sqlite3.connect(db_path)
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS history (
                expression TEXT PRIMARY KEY,
                result     REAL,
                error      TEXT
            )
        """)
        self.conn.commit()

    def add(self, expression: str, result, error: str = "") -> None:
        """Добавить или обновить запись по выражению."""
        self.conn.execute(
            "INSERT OR REPLACE INTO history (expression, result, error) VALUES (?, ?, ?)",
            (expression, result, error),
        )
        self.conn.commit()

    def get(self, expression: str):
        """Вернуть (result, error) или None, если записи нет."""
        row = self.conn.execute(
            "SELECT result, error FROM history WHERE expression = ?",
            (expression,),
        ).fetchone()
        return row  # None или (result, error)

    def delete(self, expression: str) -> None:
        """Удалить запись по выражению."""
        self.conn.execute(
            "DELETE FROM history WHERE expression = ?",
            (expression,),
        )
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()