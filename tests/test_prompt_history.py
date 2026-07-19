"""Тесты PromptHistory."""

from __future__ import annotations

import pytest

from app.model.prompt_history import PromptHistory
from app.storage.file_manager import FileManager
from app.storage.project_layout import ProjectLayout


def _make(layout: ProjectLayout, file_manager: FileManager) -> PromptHistory:
    return PromptHistory(layout, file_manager)


def test_empty_history(layout: ProjectLayout, file_manager: FileManager) -> None:
    hist = _make(layout, file_manager)
    assert hist.existing_numbers() == []
    assert hist.count() == 0
    assert hist.next_number() == 1
    assert hist.latest() is None


def test_add_first(layout: ProjectLayout, file_manager: FileManager) -> None:
    hist = _make(layout, file_manager)
    path = hist.add("Первый промпт.")
    assert path.name == "0001_prompt.txt"
    assert path.exists()
    assert hist.count() == 1


def test_add_increments(layout: ProjectLayout, file_manager: FileManager) -> None:
    hist = _make(layout, file_manager)
    hist.add("Промпт 1.")
    hist.add("Промпт 2.")
    p3 = hist.add("Промпт 3.")
    assert p3.name == "0003_prompt.txt"
    assert hist.existing_numbers() == [1, 2, 3]


def test_next_number(layout: ProjectLayout, file_manager: FileManager) -> None:
    hist = _make(layout, file_manager)
    assert hist.next_number() == 1
    hist.add("X")
    assert hist.next_number() == 2


def test_read(layout: ProjectLayout, file_manager: FileManager) -> None:
    hist = _make(layout, file_manager)
    hist.add("Содержимое промпта.")
    assert hist.read(1) == "Содержимое промпта."


def test_read_missing_raises(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    hist = _make(layout, file_manager)
    with pytest.raises(FileNotFoundError):
        hist.read(99)


def test_latest(layout: ProjectLayout, file_manager: FileManager) -> None:
    hist = _make(layout, file_manager)
    hist.add("Старый.")
    hist.add("Новый.")
    assert hist.latest() == "Новый."


def test_next_number_after_gap(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    # Создаём файл вручную с большим номером (имитация пропуска).
    hist = _make(layout, file_manager)
    file_manager.write(layout.prompt_history_file(5), "пятый")
    assert hist.existing_numbers() == [5]
    assert hist.next_number() == 6


def test_reload_sees_existing(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    hist = _make(layout, file_manager)
    hist.add("Промпт.")

    hist2 = _make(layout, file_manager)
    assert hist2.count() == 1
    assert hist2.next_number() == 2


def test_ignores_foreign_files(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    hist = _make(layout, file_manager)
    hist.add("Промпт.")
    # Посторонний файл не должен учитываться.
    file_manager.write(layout.prompt_history_dir / "readme.txt", "не в счёт")
    assert hist.existing_numbers() == [1]