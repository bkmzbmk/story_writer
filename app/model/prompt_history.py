"""История сгенерированных промптов (папка prompt_history/).

PromptHistory сохраняет каждый сгенерированный промпт в отдельный
нумерованный файл (0001_prompt.txt, 0002_prompt.txt, ...). Нумерация
автоматическая: следующий номер = максимум существующих + 1.
"""

from __future__ import annotations

import re
from pathlib import Path

from app import config
from app.storage.file_manager import FileManager
from app.storage.project_layout import ProjectLayout

#: Регулярка для извлечения номера из имени файла истории.
_NUMBER_RE = re.compile(
    re.escape(config.PROMPT_HISTORY_PREFIX)
    + r"(\d+)"
    + re.escape(config.PROMPT_HISTORY_SUFFIX)
    + re.escape(config.PROMPT_HISTORY_EXT)
    + r"$"
)


class PromptHistory:
    """Управляет папкой с историей промптов."""

    def __init__(self, layout: ProjectLayout, file_manager: FileManager) -> None:
        self._layout = layout
        self._fm = file_manager

    def existing_numbers(self) -> list[int]:
        """Отсортированный список номеров уже сохранённых промптов."""
        numbers: list[int] = []
        for path in self._fm.list_files(self._layout.prompt_history_dir):
            match = _NUMBER_RE.match(path.name)
            if match:
                numbers.append(int(match.group(1)))
        return sorted(numbers)

    def count(self) -> int:
        """Количество сохранённых промптов."""
        return len(self.existing_numbers())

    def next_number(self) -> int:
        """Следующий свободный номер (максимум существующих + 1)."""
        numbers = self.existing_numbers()
        return (numbers[-1] + 1) if numbers else 1

    def add(self, prompt_text: str) -> Path:
        """Сохраняет новый промпт в файл с очередным номером.

        Возвращает путь к созданному файлу.
        """
        number = self.next_number()
        path = self._layout.prompt_history_file(number)
        self._fm.write(path, prompt_text or "")
        return path

    def read(self, number: int) -> str:
        """Читает содержимое промпта по номеру.

        :raises FileNotFoundError: если файла с таким номером нет.
        """
        return self._fm.read(self._layout.prompt_history_file(number))

    def latest(self) -> str | None:
        """Содержимое последнего промпта или None, если истории нет."""
        numbers = self.existing_numbers()
        if not numbers:
            return None
        return self.read(numbers[-1])