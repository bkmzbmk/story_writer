"""Низкоуровневая работа с файловой системой.

FileManager инкапсулирует все операции чтения/записи текста, создание
директорий и получение списков файлов. Модель не работает с файлами напрямую —
только через этот класс, что упрощает тестирование и подмену хранилища.
"""

from __future__ import annotations

from pathlib import Path

from app import config


class FileManager:
    """Обёртка над файловыми операциями с единой кодировкой."""

    def __init__(self, encoding: str = config.ENCODING) -> None:
        self._encoding = encoding

    # --- Чтение ---------------------------------------------------------------

    def read(self, path: Path) -> str:
        """Читает текстовый файл целиком.

        :raises FileNotFoundError: если файла нет.
        """
        return Path(path).read_text(encoding=self._encoding)

    def read_or_default(self, path: Path, default: str = "") -> str:
        """Читает файл; если его нет — возвращает значение по умолчанию."""
        path = Path(path)
        if not path.exists():
            return default
        return path.read_text(encoding=self._encoding)

    # --- Запись ---------------------------------------------------------------

    def write(self, path: Path, content: str) -> None:
        """Полностью перезаписывает файл содержимым. Создаёт родительские папки."""
        path = Path(path)
        self.ensure_dir(path.parent)
        path.write_text(content, encoding=self._encoding)

    def append(self, path: Path, content: str) -> None:
        """Дописывает содержимое в конец файла. Создаёт файл, если его нет."""
        path = Path(path)
        self.ensure_dir(path.parent)
        with path.open("a", encoding=self._encoding) as fh:
            fh.write(content)

    # --- Директории -----------------------------------------------------------

    def ensure_dir(self, path: Path) -> None:
        """Создаёт директорию (и родительские), если её нет."""
        Path(path).mkdir(parents=True, exist_ok=True)

    def exists(self, path: Path) -> bool:
        """Проверяет существование файла или папки."""
        return Path(path).exists()

    # --- Списки файлов --------------------------------------------------------

    def list_files(self, directory: Path, pattern: str = "*") -> list[Path]:
        """Возвращает отсортированный список файлов в директории по маске.

        Возвращает пустой список, если директории нет.
        """
        directory = Path(directory)
        if not directory.exists():
            return []
        return sorted(p for p in directory.glob(pattern) if p.is_file())

    def copy_binary(self, source: Path, dest: Path) -> None:
        """Копирует бинарный файл source в dest (создаёт папки при необходимости)."""
        self.ensure_dir(dest.parent)
        dest.write_bytes(Path(source).read_bytes())