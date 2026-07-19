"""Фейковые реализации для тестов (без Tkinter)."""

from __future__ import annotations


class FakeView:
    """Фейковая реализация IMainView для тестирования презентера.

    Хранит содержимое полей в обычных строках и записывает вызовы, чтобы
    тесты могли проверять поведение презентера.
    """

    def __init__(self) -> None:
        self.presenter: object | None = None
        self.title: str = ""

        self.story_text: str = ""
        self.llm_response: str = ""
        self.generated_prompt: str = ""
        self.system_prompt: str = ""
        self.illustration_prompts: str = ""

        self.clipboard: str = ""
        self.messages: list[str] = []
        self.errors: list[str] = []
        self.highlights: list[tuple[int, int]] = []

        # Заготовленные ответы диалогов (тест выставляет заранее).
        self.next_new_project_dir: str | None = None
        self.next_open_project_dir: str | None = None
        self.next_open_image: str | None = None

    # --- презентер / общее ---
    def set_presenter(self, presenter: object) -> None:
        self.presenter = presenter

    def set_title(self, title: str) -> None:
        self.title = title

    # --- рассказ ---
    def get_story_text(self) -> str:
        return self.story_text

    def set_story_text(self, text: str) -> None:
        self.story_text = text

    def highlight_new_fragment(self, start_index: int, end_index: int) -> None:
        self.highlights.append((start_index, end_index))

    # --- ответ LLM ---
    def get_llm_response(self) -> str:
        return self.llm_response

    def set_llm_response(self, text: str) -> None:
        self.llm_response = text

    # --- сгенерированный промпт ---
    def get_generated_prompt(self) -> str:
        return self.generated_prompt

    def set_generated_prompt(self, text: str) -> None:
        self.generated_prompt = text

    # --- системный промпт ---
    def get_system_prompt(self) -> str:
        return self.system_prompt

    def set_system_prompt(self, text: str) -> None:
        self.system_prompt = text

    # --- промпты иллюстраций ---
    def get_illustration_prompts(self) -> str:
        return self.illustration_prompts

    def set_illustration_prompts(self, text: str) -> None:
        self.illustration_prompts = text

    # --- буфер ---
    def copy_to_clipboard(self, text: str) -> None:
        self.clipboard = text

    # --- диалоги ---
    def ask_new_project_dir(self) -> str | None:
        return self.next_new_project_dir

    def ask_open_project_dir(self) -> str | None:
        return self.next_open_project_dir

    def ask_open_image(self) -> str | None:
        return self.next_open_image

    # --- уведомления ---
    def show_message(self, message: str) -> None:
        self.messages.append(message)

    def show_error(self, message: str) -> None:
        self.errors.append(message)