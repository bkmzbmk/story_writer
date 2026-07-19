"""Тесты SystemPrompt."""

from __future__ import annotations

from app.model.system_prompt import SystemPrompt
from app.storage.file_manager import FileManager
from app.storage.project_layout import ProjectLayout


def test_initial_empty(layout: ProjectLayout, file_manager: FileManager) -> None:
    sp = SystemPrompt(layout, file_manager)
    assert sp.text == ""
    assert sp.is_empty()


def test_load_missing(layout: ProjectLayout, file_manager: FileManager) -> None:
    sp = SystemPrompt(layout, file_manager)
    sp.load()
    assert sp.text == ""


def test_set_and_save(layout: ProjectLayout, file_manager: FileManager) -> None:
    sp = SystemPrompt(layout, file_manager)
    sp.set_text("Ты — писатель.")
    assert sp.text == "Ты — писатель."
    assert file_manager.read(layout.system_prompt_md) == "Ты — писатель."


def test_reload(layout: ProjectLayout, file_manager: FileManager) -> None:
    sp = SystemPrompt(layout, file_manager)
    sp.set_text("Системный промпт.")

    sp2 = SystemPrompt(layout, file_manager)
    sp2.load()
    assert sp2.text == "Системный промпт."


def test_set_none_becomes_empty(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    sp = SystemPrompt(layout, file_manager)
    sp.set_text(None)  # type: ignore[arg-type]
    assert sp.text == ""