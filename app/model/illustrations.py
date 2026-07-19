"""Библиотека иллюстраций (папка illustrations/).

IllustrationLibrary сохраняет промпты для иллюстраций в нумерованные
txt-файлы (001.txt, 002.txt, ...). Сами png-изображения пользователь
добавляет вручную из nano banana, называя их тем же номером (001.png).
Класс умеет сопоставлять промпт и картинку по номеру.
"""

from __future__ import annotations

import re
from pathlib import Path

from app import config
from app.storage.file_manager import FileManager
from app.storage.project_layout import ProjectLayout

#: Регулярка для номера в имени txt-файла промпта иллюстрации.
_PROMPT_NUMBER_RE = re.compile(r"(\d+)" + re.escape(config.ILLUSTRATION_PROMPT_EXT) + r"$")


class IllustrationLibrary:
    """Управляет папкой иллюстраций: промпты (txt) и картинки (png)."""

    def __init__(self, layout: ProjectLayout, file_manager: FileManager) -> None:
        self._layout = layout
        self._fm = file_manager

    def existing_numbers(self) -> list[int]:
        """Отсортированный список номеров сохранённых промптов иллюстраций."""
        numbers: list[int] = []
        pattern = "*" + config.ILLUSTRATION_PROMPT_EXT
        for path in self._fm.list_files(self._layout.illustrations_dir, pattern):
            match = _PROMPT_NUMBER_RE.search(path.name)
            if match:
                numbers.append(int(match.group(1)))
        return sorted(numbers)

    def count(self) -> int:
        """Количество сохранённых промптов иллюстраций."""
        return len(self.existing_numbers())

    def next_number(self) -> int:
        """Следующий свободный номер иллюстрации."""
        numbers = self.existing_numbers()
        return (numbers[-1] + 1) if numbers else 1

    def add_prompt(self, prompt_text: str) -> Path:
        """Сохраняет промпт иллюстрации в файл с очередным номером.

        Возвращает путь к созданному txt-файлу.
        """
        number = self.next_number()
        path = self._layout.illustration_prompt_file(number)
        self._fm.write(path, prompt_text or "")
        return path

    def add_prompts(self, prompts: list[str]) -> list[Path]:
        """Сохраняет несколько промптов подряд. Пустые — пропускает."""
        paths: list[Path] = []
        for prompt in prompts:
            if prompt and prompt.strip():
                paths.append(self.add_prompt(prompt))
        return paths

    def read_prompt(self, number: int) -> str:
        """Читает промпт иллюстрации по номеру.

        :raises FileNotFoundError: если файла нет.
        """
        return self._fm.read(self._layout.illustration_prompt_file(number))

    def has_image(self, number: int) -> bool:
        """True, если для номера есть png-изображение."""
        return self._fm.exists(self._layout.illustration_image_file(number))

    def missing_images(self) -> list[int]:
        """Номера промптов, для которых пользователь ещё не добавил png."""
        return [n for n in self.existing_numbers() if not self.has_image(n)]

    def existing_image_numbers(self) -> list[int]:
        """Номера имеющихся png-картинок."""
        numbers: list[int] = []
        pattern = "*" + config.ILLUSTRATION_IMAGE_EXT
        for path in self._fm.list_files(self._layout.illustrations_dir, pattern):
            match = re.search(r"(\d+)$", path.stem)
            if match:
                numbers.append(int(match.group(1)))
        return sorted(numbers)

    def next_number_for_image(self) -> int:
        """Следующий свободный номер с учётом и промптов, и картинок."""
        all_numbers = set(self.existing_numbers()) | set(self.existing_image_numbers())
        return (max(all_numbers) + 1) if all_numbers else 1