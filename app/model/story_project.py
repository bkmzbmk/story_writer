"""Центральный агрегат проекта рассказа.

StoryProject связывает воедино все модели (текст, лор, системный промпт,
шаблон, история промптов, иллюстрации), а также layout и file_manager.
Отвечает за создание скелета проекта на диске, загрузку/сохранение и две
ключевые операции рабочего цикла:

- process_response(raw) — разобрать ответ LLM и разложить по моделям;
- build_prompt(...)     — собрать контекст, отрендерить шаблон, сохранить
                          результат в историю промптов.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from app import config
from app.model.illustrations import IllustrationLibrary
from app.model.lore import Lore
from app.model.prompt_history import PromptHistory
from app.model.prompt_template import PromptTemplate
from app.model.response_parser import ResponseParser
from app.model.story_text import StoryText
from app.model.system_prompt import SystemPrompt
from app.storage.file_manager import FileManager
from app.storage.project_layout import ProjectLayout


@dataclass(frozen=True)
class ProcessResult:
    """Итог обработки одного ответа LLM — что именно изменилось."""

    story_added: bool = False
    lore_updated: bool = False
    illustrations_added: list[int] = field(default_factory=list)
    next_hints: str = ""

    def is_empty(self) -> bool:
        """True, если из ответа не удалось извлечь ничего полезного."""
        return (
            not self.story_added
            and not self.lore_updated
            and not self.illustrations_added
            and not self.next_hints.strip()
        )


class StoryProject:
    """Агрегат всего проекта рассказа."""

    def __init__(
        self,
        layout: ProjectLayout,
        file_manager: FileManager,
        parser: ResponseParser | None = None,
    ) -> None:
        self._layout = layout
        self._fm = file_manager
        self._parser = parser or ResponseParser()

        # Дочерние модели.
        self.story_text = StoryText(layout, file_manager)
        self.lore = Lore(layout, file_manager)
        self.system_prompt = SystemPrompt(layout, file_manager)
        self.prompt_template = PromptTemplate()
        self.prompt_history = PromptHistory(layout, file_manager)
        self.illustrations = IllustrationLibrary(layout, file_manager)

        #: Текущая глава — служебное значение для плейсхолдера {chapter}.
        self.chapter: str = ""

    # ------------------------------------------------------------------ #
    # Свойства
    # ------------------------------------------------------------------ #

    @property
    def layout(self) -> ProjectLayout:
        return self._layout

    @property
    def root(self) -> Path:
        return self._layout.root

    def exists(self) -> bool:
        """True, если проект уже создан на диске (есть основные файлы)."""
        return all(self._fm.exists(p) for p in self._layout.all_files())

    # ------------------------------------------------------------------ #
    # Жизненный цикл
    # ------------------------------------------------------------------ #

    def create(self) -> None:
        """Создаёт скелет проекта на диске: папки и дефолтные файлы.

        Существующие файлы НЕ перезаписываются (безопасно вызывать повторно).
        Шаблон промпта заполняется значением по умолчанию.
        """
        for directory in self._layout.all_dirs():
            self._fm.ensure_dir(directory)

        # Дефолтный шаблон промпта.
        if not self._fm.exists(self._layout.prompt_template_txt):
            self.prompt_template = PromptTemplate.default()
            self._fm.write(
                self._layout.prompt_template_txt, self.prompt_template.text
            )

        # Пустые заготовки основных файлов (если ещё не созданы).
        for path in (
            self._layout.story_tex,
            self._layout.info_md,
            self._layout.system_prompt_md,
        ):
            if not self._fm.exists(path):
                self._fm.write(path, "")

        self.load()

    def load(self) -> None:
        """Загружает все части проекта с диска."""
        self.story_text.load()
        self.lore.load()
        self.system_prompt.load()
        self.prompt_template = PromptTemplate(
            self._fm.read_or_default(
                self._layout.prompt_template_txt,
                PromptTemplate.default().text,
            )
        )

    def save(self) -> None:
        """Сохраняет редактируемые части проекта на диск."""
        self.story_text.save()
        self.lore.save()
        self.system_prompt.save()
        self._fm.write(self._layout.prompt_template_txt, self.prompt_template.text)

    # ------------------------------------------------------------------ #
    # Основные операции рабочего цикла
    # ------------------------------------------------------------------ #

    def process_response(self, raw: str | None) -> ProcessResult:
        """Разбирает ответ LLM и раскладывает секции по моделям.

        Возвращает ProcessResult с описанием изменений. Пустые секции не
        приводят к изменениям. Иллюстрации сохраняются как промпты (txt).
        """
        parsed = self._parser.parse(raw)

        story_added = False
        if parsed.story_addition.strip():
            self.story_text.append(parsed.story_addition)
            story_added = True

        lore_updated = False
        if parsed.lore_updates.strip():
            self.lore.append(parsed.lore_updates)
            lore_updated = True

        added_numbers: list[int] = []
        for prompt in parsed.illustration_prompts:
            if prompt.strip():
                path = self.illustrations.add_prompt(prompt)
                added_numbers.append(_number_from_illustration_path(path))

        return ProcessResult(
            story_added=story_added,
            lore_updated=lore_updated,
            illustrations_added=added_numbers,
            next_hints=parsed.next_hints,
        )

    def build_prompt(
        self,
        next_hints: str = "",
        chapter: str | None = None,
        last_text_paragraphs: int | None = None,
        save_to_history: bool = True,
    ) -> str:
        """Собирает контекст, рендерит шаблон и (опц.) пишет в историю.

        :param next_hints: подсказки для следующего фрагмента (обычно берутся
            из ProcessResult.next_hints предыдущего шага).
        :param chapter: значение для {chapter}; если None — берётся self.chapter.
        :param last_text_paragraphs: сколько последних абзацев рассказа
            подставить в {last_text}; если None — config.LAST_TEXT_PARAGRAPHS.
        :param save_to_history: сохранять ли результат в prompt_history/.
        :return: готовый текст промпта.
        """
        n = (
            last_text_paragraphs
            if last_text_paragraphs is not None
            else config.LAST_TEXT_PARAGRAPHS
        )
        context = {
            config.PLACEHOLDER_SYSTEM_PROMPT: self.system_prompt.text,
            config.PLACEHOLDER_LORE: self.lore.text,
            config.PLACEHOLDER_LAST_TEXT: self.story_text.last_paragraphs(n),
            config.PLACEHOLDER_CHAPTER: (
                chapter if chapter is not None else self.chapter
            ),
            config.PLACEHOLDER_NEXT_HINTS: next_hints,
        }
        rendered = self.prompt_template.render(context)

        if save_to_history:
            self.prompt_history.add(rendered)

        return rendered

    def add_illustration_image(self, source_png: Path | str) -> tuple[int, str]:
        """Копирует внешний png в illustrations/ под очередным номером и
        вставляет LaTeX-блок картинки в конец текста рассказа.

        :param source_png: путь к исходному изображению.
        :return: (номер иллюстрации, относительный путь png от корня проекта).
        :raises FileNotFoundError: если исходный файл не найден.
        """
        source = Path(source_png)
        if not source.exists():
            raise FileNotFoundError(f"Файл не найден: {source}")

        number = self.illustrations.next_number_for_image()
        dest = self._layout.illustration_image_file(number)
        self._fm.copy_binary(source, dest)

        rel_path = dest.relative_to(self._layout.root).as_posix()
        latex_block = config.ILLUSTRATION_LATEX_TEMPLATE.replace(
            config.ILLUSTRATION_PATH_PLACEHOLDER, rel_path
        )
        self.story_text.append(latex_block)

        return number, rel_path


def _number_from_illustration_path(path: Path) -> int:
    """Извлекает числовой номер из имени файла иллюстрации (001.txt -> 1)."""
    return int(path.stem)

