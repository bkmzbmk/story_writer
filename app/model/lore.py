"""Модель лора / линии повествования (info.md).

Lore хранит основную информацию о мире и сюжете. В отличие от текста
рассказа, лор чаще обновляется дописыванием заметок, но поддерживает и
полную замену.
"""

from __future__ import annotations

from app.storage.file_manager import FileManager
from app.storage.project_layout import ProjectLayout

_SEPARATOR = "\n\n"


class Lore:
    """Инкапсулирует лор проекта и работу с файлом info.md."""

    def __init__(self, layout: ProjectLayout, file_manager: FileManager) -> None:
        self._layout = layout
        self._fm = file_manager
        self._text: str = ""

    @property
    def text(self) -> str:
        """Полный текст лора."""
        return self._text

    def is_empty(self) -> bool:
        """True, если лор пуст."""
        return not self._text.strip()

    def load(self) -> None:
        """Читает лор из info.md (если файла нет — пустая строка)."""
        self._text = self._fm.read_or_default(self._layout.info_md, "")

    def save(self) -> None:
        """Полностью перезаписывает info.md текущим текстом."""
        self._fm.write(self._layout.info_md, self._text)

    def append(self, addition: str) -> None:
        """Дописывает обновление лора с разделителем. Пустое — игнорируется."""
        addition = (addition or "").strip()
        if not addition:
            return
        if self._text.strip():
            self._text = self._text.rstrip() + _SEPARATOR + addition
        else:
            self._text = addition
        self.save()

    def set_text(self, text: str) -> None:
        """Полностью заменяет лор."""
        self._text = text or ""
        self.save()