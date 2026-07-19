"""Тесты IllustrationLibrary."""

from __future__ import annotations

import pytest

from app.model.illustrations import IllustrationLibrary
from app.storage.file_manager import FileManager
from app.storage.project_layout import ProjectLayout


def _make(layout: ProjectLayout, file_manager: FileManager) -> IllustrationLibrary:
    return IllustrationLibrary(layout, file_manager)


def test_empty(layout: ProjectLayout, file_manager: FileManager) -> None:
    lib = _make(layout, file_manager)
    assert lib.existing_numbers() == []
    assert lib.count() == 0
    assert lib.next_number() == 1


def test_add_prompt(layout: ProjectLayout, file_manager: FileManager) -> None:
    lib = _make(layout, file_manager)
    path = lib.add_prompt("Замок на закате.")
    assert path.name == "001.txt"
    assert path.exists()
    assert lib.read_prompt(1) == "Замок на закате."


def test_add_prompt_increments(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    lib = _make(layout, file_manager)
    lib.add_prompt("Первая.")
    p2 = lib.add_prompt("Вторая.")
    assert p2.name == "002.txt"
    assert lib.existing_numbers() == [1, 2]


def test_add_prompts_multiple(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    lib = _make(layout, file_manager)
    paths = lib.add_prompts(["A", "B", "C"])
    assert [p.name for p in paths] == ["001.txt", "002.txt", "003.txt"]


def test_add_prompts_skips_empty(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    lib = _make(layout, file_manager)
    paths = lib.add_prompts(["Есть.", "", "   ", "Тоже есть."])
    assert len(paths) == 2
    assert lib.existing_numbers() == [1, 2]


def test_read_missing_raises(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    lib = _make(layout, file_manager)
    with pytest.raises(FileNotFoundError):
        lib.read_prompt(42)


def test_has_image_false(layout: ProjectLayout, file_manager: FileManager) -> None:
    lib = _make(layout, file_manager)
    lib.add_prompt("Без картинки.")
    assert lib.has_image(1) is False


def test_has_image_true(layout: ProjectLayout, file_manager: FileManager) -> None:
    lib = _make(layout, file_manager)
    lib.add_prompt("С картинкой.")
    # Имитируем добавленный пользователем png.
    file_manager.write(layout.illustration_image_file(1), "fake-png-bytes")
    assert lib.has_image(1) is True


def test_missing_images(layout: ProjectLayout, file_manager: FileManager) -> None:
    lib = _make(layout, file_manager)
    lib.add_prompts(["Один.", "Два.", "Три."])
    # Картинку добавили только для №2.
    file_manager.write(layout.illustration_image_file(2), "png")
    assert lib.missing_images() == [1, 3]


def test_reload_sees_existing(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    lib = _make(layout, file_manager)
    lib.add_prompt("Промпт.")

    lib2 = _make(layout, file_manager)
    assert lib2.count() == 1
    assert lib2.next_number() == 2


def test_ignores_png_in_numbers(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    # png не должны попадать в existing_numbers (считаем только txt-промпты).
    lib = _make(layout, file_manager)
    lib.add_prompt("Промпт.")
    file_manager.write(layout.illustration_image_file(1), "png")
    assert lib.existing_numbers() == [1]  # ровно один txt, не два