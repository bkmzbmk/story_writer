"""Презентер главного окна (MVP).

MainPresenter связывает IMainView и StoryProject. Он не знает про Tkinter,
работает только через контракт view и модель. Обрабатывает действия
пользователя (кнопки, меню) и синхронизирует данные между полями и моделью.
"""

from __future__ import annotations

from pathlib import Path

from app import config
from app.model.story_project import ProcessResult, StoryProject
from app.storage.file_manager import FileManager
from app.storage.project_layout import ProjectLayout
from app.view.interfaces import IMainView


class MainPresenter:
    """Презентер главного окна приложения."""

    def __init__(
        self,
        view: IMainView,
        file_manager: FileManager | None = None,
    ) -> None:
        self._view = view
        self._fm = file_manager or FileManager()
        self._project: StoryProject | None = None

        self._view.set_presenter(self)

    # ------------------------------------------------------------------ #
    # Свойства / вспомогательное
    # ------------------------------------------------------------------ #

    @property
    def project(self) -> StoryProject | None:
        return self._project

    def _has_project(self) -> bool:
        if self._project is None:
            self._view.show_error("Сначала создайте или откройте проект.")
            return False
        return True

    def _make_project(self, root: Path | str) -> StoryProject:
        layout = ProjectLayout(root)
        return StoryProject(layout, self._fm)

    # ------------------------------------------------------------------ #
    # Меню: проект
    # ------------------------------------------------------------------ #

    def on_new_project(self) -> None:
        """Создаёт новый проект в выбранной пользователем папке."""
        directory = self._view.ask_new_project_dir()
        if not directory:
            return
        try:
            self._project = self._make_project(directory)
            self._project.create()
        except OSError as exc:
            self._view.show_error(f"Не удалось создать проект: {exc}")
            self._project = None
            return
        self._load_project_into_view()
        self._generate_and_show_prompt()
        self._view.set_title(Path(directory).name)
        self._view.show_message("Проект создан. Стартовый промпт готов.")

    def on_open_project(self) -> None:
        """Открывает существующий проект из выбранной папки."""
        directory = self._view.ask_open_project_dir()
        if not directory:
            return
        project = self._make_project(directory)
        if not project.exists():
            self._view.show_error("В выбранной папке нет проекта.")
            return
        try:
            project.load()
        except OSError as exc:
            self._view.show_error(f"Не удалось открыть проект: {exc}")
            return
        self._project = project
        self._load_project_into_view()
        self._generate_and_show_prompt()
        self._view.set_title(Path(directory).name)
        self._view.show_message("Проект открыт. Промпт для продолжения готов.")

    def on_save_project(self) -> None:
        """Сохраняет текущее состояние полей в проект на диск."""
        if not self._has_project():
            return
        assert self._project is not None
        self._collect_view_into_project()
        try:
            self._project.save()
        except OSError as exc:
            self._view.show_error(f"Не удалось сохранить: {exc}")
            return
        self._view.show_message("Проект сохранён.")

    # ------------------------------------------------------------------ #
    # Кнопки
    # ------------------------------------------------------------------ #

    def on_process_response(self) -> None:
        """Обрабатывает ответ LLM: обновляет модель и генерирует новый промпт."""
        if not self._has_project():
            return
        assert self._project is not None

        # Актуализируем редактируемые пользователем поля перед обработкой.
        self._collect_view_into_project()

        raw = self._view.get_llm_response()
        result = self._project.process_response(raw)

        if result.is_empty():
            self._view.show_error(
                "В ответе LLM не найдено размеченных секций."
            )
            return

        # Отразить обновления в полях.
        self._view.set_story_text(self._project.story_text.text)
        self._refresh_illustration_prompts()

        # Сразу собрать новый промпт из свежих подсказок.
        self._generate_and_show_prompt(next_hints=result.next_hints)

        # Сохранить изменения на диск.
        try:
            self._project.save()
        except OSError as exc:
            self._view.show_error(f"Ошибка сохранения: {exc}")
            return

        self._view.show_message(self._describe_result(result))

    def on_copy_prompt(self) -> None:
        """Копирует сгенерированный промпт в буфер обмена."""
        text = self._view.get_generated_prompt()
        if not text.strip():
            self._view.show_error("Промпт пуст — нечего копировать.")
            return
        self._view.copy_to_clipboard(text)
        self._view.show_message("Промпт скопирован.")

    def on_copy_illustration_prompt(self) -> None:
        """Копирует промпты иллюстраций в буфер обмена."""
        text = self._view.get_illustration_prompts()
        if not text.strip():
            self._view.show_error("Нет промптов для иллюстраций.")
            return
        self._view.copy_to_clipboard(text)
        self._view.show_message("Промпт для картинки скопирован.")

    def on_add_image(self) -> None:
        """Добавляет выбранную картинку в проект и вставляет блок в рассказ."""
        if not self._has_project():
            return
        assert self._project is not None

        source = self._view.ask_open_image()
        if not source:
            return

        # Сохраняем текущий текст рассказа перед вставкой блока.
        self._project.story_text.set_text(self._view.get_story_text())

        try:
            number, rel_path = self._project.add_illustration_image(source)
        except (OSError, FileNotFoundError) as exc:
            self._view.show_error(f"Не удалось добавить картинку: {exc}")
            return

        self._view.set_story_text(self._project.story_text.text)
        try:
            self._project.save()
        except OSError as exc:
            self._view.show_error(f"Ошибка сохранения: {exc}")
            return
        self._view.show_message(f"Картинка добавлена ({rel_path}).")

    # ------------------------------------------------------------------ #
    # Синхронизация view <-> project
    # ------------------------------------------------------------------ #

    def _load_project_into_view(self) -> None:
        """Заливает содержимое модели во все поля view."""
        assert self._project is not None
        self._view.set_story_text(self._project.story_text.text)
        self._view.set_system_prompt(self._project.system_prompt.text)
        self._view.set_llm_response("")
        self._view.set_generated_prompt("")
        self._refresh_illustration_prompts()

    def _generate_and_show_prompt(self, next_hints: str = "") -> None:
        """Собирает промпт из текущего состояния и показывает его во view.

        Промпт сохраняется в историю. Используется и при старте проекта
        (стартовый промпт), и после обработки ответа LLM.
        """
        assert self._project is not None
        prompt = self._project.build_prompt(next_hints=next_hints)
        self._view.set_generated_prompt(prompt)

    def _collect_view_into_project(self) -> None:
        """Забирает редактируемые поля из view в модель (без сохранения)."""
        assert self._project is not None
        self._project.story_text.set_text(self._view.get_story_text())
        self._project.system_prompt.set_text(self._view.get_system_prompt())

    def _refresh_illustration_prompts(self) -> None:
        """Обновляет поле промптов иллюстраций из библиотеки."""
        assert self._project is not None
        prompts = [
            self._project.illustrations.read_prompt(n)
            for n in self._project.illustrations.existing_numbers()
        ]
        self._view.set_illustration_prompts(
            config.ILLUSTRATION_PROMPTS_SEPARATOR.join(prompts)
        )

    def on_generate_prompt(self) -> None:
        """Генерирует промпт из текущих полей (системный промпт, лор, текст)."""
        if not self._has_project():
            return
        # Забираем свежие правки пользователя в модель.
        self._collect_view_into_project()
        self._generate_and_show_prompt()
        self._view.show_message("Промпт сгенерирован.")

    # ------------------------------------------------------------------ #
    # Прочее
    # ------------------------------------------------------------------ #

    @staticmethod
    def _describe_result(result: ProcessResult) -> str:
        """Формирует человекочитаемое описание изменений."""
        parts: list[str] = []
        if result.story_added:
            parts.append("текст обновлён")
        if result.lore_updated:
            parts.append("лор обновлён")
        if result.illustrations_added:
            parts.append(f"иллюстраций: +{len(result.illustrations_added)}")
        return "Готово: " + ", ".join(parts) + "."