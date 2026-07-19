"""Тесты Lore."""

from __future__ import annotations

from app.model.lore import Lore
from app.storage.file_manager import FileManager
from app.storage.project_layout import ProjectLayout


def test_initial_empty(layout: ProjectLayout, file_manager: FileManager) -> None:
    lore = Lore(layout, file_manager)
    assert lore.text == ""
    assert lore.is_empty()


def test_load_missing(layout: ProjectLayout, file_manager: FileManager) -> None:
    lore = Lore(layout, file_manager)
    lore.load()
    assert lore.text == ""


def test_append(layout: ProjectLayout, file_manager: FileManager) -> None:
    lore = Lore(layout, file_manager)
    lore.append("Мир: фэнтези.")
    lore.append("Герой: эльф.")
    assert lore.text == "Мир: фэнтези.\n\nГерой: эльф."


def test_append_creates_info_md(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    lore = Lore(layout, file_manager)
    lore.append("Заметка.")
    assert layout.info_md.exists()
    assert file_manager.read(layout.info_md) == "Заметка."


def test_append_empty_ignored(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    lore = Lore(layout, file_manager)
    lore.append("Есть.")
    lore.append("")
    lore.append("   ")
    assert lore.text == "Есть."


def test_set_text(layout: ProjectLayout, file_manager: FileManager) -> None:
    lore = Lore(layout, file_manager)
    lore.append("Старое.")
    lore.set_text("Новое.")
    assert lore.text == "Новое."


def test_save_and_reload(layout: ProjectLayout, file_manager: FileManager) -> None:
    lore = Lore(layout, file_manager)
    lore.append("Сохранённый лор.")

    lore2 = Lore(layout, file_manager)
    lore2.load()
    assert lore2.text == "Сохранённый лор."