"""Пути к файлам и папкам внутри проекта одного рассказа.

ProjectLayout — единственный источник истины о том, где что лежит.
Все остальные классы спрашивают пути здесь, а не строят их сами.
"""

from __future__ import annotations

from pathlib import Path

from app import config


class ProjectLayout:
    """Вычисляет пути к элементам проекта относительно корневой папки."""

    def __init__(self, root: Path | str) -> None:
        self._root = Path(root)

    @property
    def root(self) -> Path:
        """Корневая папка проекта рассказа."""
        return self._root

    # --- Файлы ----------------------------------------------------------------

    @property
    def story_tex(self) -> Path:
        return self._root / config.STORY_FILENAME

    @property
    def info_md(self) -> Path:
        return self._root / config.INFO_FILENAME

    @property
    def system_prompt_md(self) -> Path:
        return self._root / config.SYSTEM_PROMPT_FILENAME

    @property
    def prompt_template_txt(self) -> Path:
        return self._root / config.PROMPT_TEMPLATE_FILENAME

    # --- Папки ----------------------------------------------------------------

    @property
    def illustrations_dir(self) -> Path:
        return self._root / config.ILLUSTRATIONS_DIRNAME

    @property
    def prompt_history_dir(self) -> Path:
        return self._root / config.PROMPT_HISTORY_DIRNAME

    # --- Вспомогательные конструкторы имён ------------------------------------

    def prompt_history_file(self, number: int) -> Path:
        """Путь к файлу истории промпта по номеру (нумерация с 1)."""
        num = str(number).zfill(config.PROMPT_HISTORY_NUM_WIDTH)
        name = (
            f"{config.PROMPT_HISTORY_PREFIX}{num}"
            f"{config.PROMPT_HISTORY_SUFFIX}{config.PROMPT_HISTORY_EXT}"
        )
        return self.prompt_history_dir / name

    def illustration_prompt_file(self, number: int) -> Path:
        """Путь к txt-файлу с промптом иллюстрации по номеру."""
        num = str(number).zfill(config.ILLUSTRATION_NUM_WIDTH)
        return self.illustrations_dir / f"{num}{config.ILLUSTRATION_PROMPT_EXT}"

    def illustration_image_file(self, number: int) -> Path:
        """Путь к png-файлу иллюстрации по номеру."""
        num = str(number).zfill(config.ILLUSTRATION_NUM_WIDTH)
        return self.illustrations_dir / f"{num}{config.ILLUSTRATION_IMAGE_EXT}"

    # --- Список всех обязательных путей ---------------------------------------

    def all_files(self) -> list[Path]:
        """Основные файлы проекта (для создания/проверки скелета)."""
        return [
            self.story_tex,
            self.info_md,
            self.system_prompt_md,
            self.prompt_template_txt,
        ]

    def all_dirs(self) -> list[Path]:
        """Все папки проекта (корень + подпапки)."""
        return [self._root, self.illustrations_dir, self.prompt_history_dir]