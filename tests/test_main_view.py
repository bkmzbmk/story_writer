"""Smoke-тесты MainView. Пропускаются, если нет дисплея (headless)."""

from __future__ import annotations

import tkinter as tk

import pytest

from app.view.interfaces import IMainView
from app.view.main_view import MainView


@pytest.fixture
def view():
    try:
        root = tk.Tk()
    except tk.TclError:
        pytest.skip("Нет доступного дисплея для Tkinter.")
    root.withdraw()  # не показывать окно во время тестов
    v = MainView(root)
    yield v
    root.destroy()


def test_view_implements_protocol(view: MainView) -> None:
    assert isinstance(view, IMainView)


def test_text_fields_round_trip(view: MainView) -> None:
    view.set_story_text("Рассказ.")
    view.set_system_prompt("Система.")
    view.set_llm_response("Ответ.")
    view.set_generated_prompt("Промпт.")
    view.set_illustration_prompts("Картинки.")

    assert view.get_story_text() == "Рассказ."
    assert view.get_system_prompt() == "Система."
    assert view.get_llm_response() == "Ответ."
    assert view.get_generated_prompt() == "Промпт."
    assert view.get_illustration_prompts() == "Картинки."


def test_set_text_replaces(view: MainView) -> None:
    view.set_story_text("Первый.")
    view.set_story_text("Второй.")
    assert view.get_story_text() == "Второй."


def test_multiline_preserved(view: MainView) -> None:
    view.set_story_text("Строка 1\nСтрока 2\n\nАбзац 2")
    assert view.get_story_text() == "Строка 1\nСтрока 2\n\nАбзац 2"


def test_title(view: MainView) -> None:
    view.set_title("МойПроект")
    assert "МойПроект" in view.root.title()


def test_highlight_out_of_range_is_safe(view: MainView) -> None:
    view.set_story_text("abc")
    view.highlight_new_fragment(0, 999)  # не должно падать


def test_presenter_callbacks_safe_without_presenter(view: MainView) -> None:
    # Без презентера нажатия кнопок не должны падать.
    view._on_process()          # noqa: SLF001
    view._on_copy_prompt()      # noqa: SLF001
    view._on_add_image()        # noqa: SLF001