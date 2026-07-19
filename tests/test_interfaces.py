"""Тесты контракта IMainView (через FakeView)."""

from __future__ import annotations

from app.view.interfaces import IMainView
from tests.fakes import FakeView


def test_fake_view_implements_protocol() -> None:
    view = FakeView()
    # runtime_checkable Protocol: проверяем структурное соответствие.
    assert isinstance(view, IMainView)


def test_fields_round_trip() -> None:
    view = FakeView()
    view.set_story_text("Рассказ.")
    view.set_llm_response("Ответ.")
    view.set_generated_prompt("Промпт.")
    view.set_system_prompt("Система.")
    view.set_illustration_prompts("Картинки.")

    assert view.get_story_text() == "Рассказ."
    assert view.get_llm_response() == "Ответ."
    assert view.get_generated_prompt() == "Промпт."
    assert view.get_system_prompt() == "Система."
    assert view.get_illustration_prompts() == "Картинки."


def test_clipboard_and_notifications() -> None:
    view = FakeView()
    view.copy_to_clipboard("copied")
    view.show_message("ok")
    view.show_error("bad")
    assert view.clipboard == "copied"
    assert view.messages == ["ok"]
    assert view.errors == ["bad"]


def test_dialogs_return_prepared_values() -> None:
    view = FakeView()
    view.next_new_project_dir = "/tmp/new"
    view.next_open_project_dir = "/tmp/open"
    view.next_open_image = "/tmp/pic.png"
    assert view.ask_new_project_dir() == "/tmp/new"
    assert view.ask_open_project_dir() == "/tmp/open"
    assert view.ask_open_image() == "/tmp/pic.png"