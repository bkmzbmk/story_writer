"""Модель системного промпта для LLM (system_prompt.md).

SystemPrompt — простая обёртка над одним файлом: прочитать и записать.
Дописывание тут не нужно — системный промпт редактируется целиком.
"""

from __future__ import annotations

from app.storage.file_manager import FileManager
from app.storage.project_layout import ProjectLayout


class SystemPrompt:
    """Инкапсулирует системный промпт и работу с файлом system_prompt.md."""

    def __init__(self, layout: ProjectLayout, file_manager: FileManager) -> None:
        self._layout = layout
        self._fm = file_manager
        self._text: str = ""

    @property
    def text(self) -> str:
        """Текст системного промпта."""
        return self._text

    def is_empty(self) -> bool:
        """True, если системный промпт пуст."""
        return not self._text.strip()

    def load(self) -> None:
        """Читает системный промпт (если файла нет — пустая строка)."""
        self._text = self._fm.read_or_default(self._layout.system_prompt_md, "")

    def save(self) -> None:
        """Перезаписывает system_prompt.md текущим текстом."""
        self._fm.write(self._layout.system_prompt_md, self._text)

    def set_text(self, text: str) -> None:
        """Полностью заменяет системный промпт."""
        self._text = text or ""
        self.save()