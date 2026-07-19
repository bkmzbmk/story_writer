"""Модель текста рассказа (story.tex).

StoryText хранит накопленный текст рассказа в памяти и синхронизируется
с файлом story.tex через FileManager. Режим работы — накопление: новые
фрагменты дописываются в конец с разделителем в виде пустой строки.
"""

from __future__ import annotations

from app.storage.file_manager import FileManager
from app.storage.project_layout import ProjectLayout

#: Разделитель между добавляемыми фрагментами (пустая строка между абзацами).
_SEPARATOR = "\n\n"


class StoryText:
    """Инкапсулирует текст рассказа и работу с файлом story.tex."""

    def __init__(self, layout: ProjectLayout, file_manager: FileManager) -> None:
        self._layout = layout
        self._fm = file_manager
        self._text: str = ""

    @property
    def text(self) -> str:
        """Полный накопленный текст рассказа."""
        return self._text

    def is_empty(self) -> bool:
        """True, если текста ещё нет."""
        return not self._text.strip()

    def load(self) -> None:
        """Читает текст из story.tex (если файла нет — пустая строка)."""
        self._text = self._fm.read_or_default(self._layout.story_tex, "")

    def save(self) -> None:
        """Полностью перезаписывает story.tex текущим текстом."""
        self._fm.write(self._layout.story_tex, self._text)

    def append(self, fragment: str) -> None:
        """Добавляет фрагмент в конец текста с разделителем.

        Пустой/пробельный фрагмент игнорируется. Файл при этом обновляется.
        """
        fragment = (fragment or "").strip()
        if not fragment:
            return
        if self._text.strip():
            self._text = self._text.rstrip() + _SEPARATOR + fragment
        else:
            self._text = fragment
        self.save()

    def set_text(self, text: str) -> None:
        """Полностью заменяет текст (например, при ручном редактировании)."""
        self._text = text or ""
        self.save()

    def paragraphs(self) -> list[str]:
        """Разбивает текст на абзацы по пустым строкам (без пустых элементов)."""
        raw_parts = self._text.split("\n\n")
        return [p.strip() for p in raw_parts if p.strip()]

    def last_paragraphs(self, n: int) -> str:
        """Возвращает последние n абзацев, склеенных разделителем.

        Используется для плейсхолдера {last_text} в промпте, чтобы не
        передавать LLM весь рассказ целиком. При n <= 0 возвращает "".
        """
        if n <= 0:
            return ""
        return _SEPARATOR.join(self.paragraphs()[-n:])