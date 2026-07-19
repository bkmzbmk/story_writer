"""Тесты MainPresenter (на FakeView, без Tkinter)."""

from __future__ import annotations

from pathlib import Path

import pytest

from app.presenter.main_presenter import MainPresenter
from app.storage.file_manager import FileManager
from tests.fakes import FakeView


@pytest.fixture
def view() -> FakeView:
    return FakeView()


@pytest.fixture
def presenter(view: FakeView, file_manager: FileManager) -> MainPresenter:
    return MainPresenter(view, file_manager)


def _fake_png(tmp_path: Path) -> Path:
    png = tmp_path / "source.png"
    png.write_bytes(b"\x89PNG\r\n\x1a\nfake")
    return png


# --------------------------- инициализация ---------------------------- #

def test_presenter_registers_itself(view: FakeView, presenter: MainPresenter) -> None:
    assert view.presenter is presenter


def test_actions_without_project(view: FakeView, presenter: MainPresenter) -> None:
    presenter.on_process_response()
    presenter.on_save_project()
    presenter.on_add_image()
    assert view.errors  # каждое действие ругается, что проекта нет


# --------------------------- новый / открытие ------------------------- #

def test_new_project(
    view: FakeView, presenter: MainPresenter, tmp_path: Path
) -> None:
    view.next_new_project_dir = str(tmp_path / "proj")
    presenter.on_new_project()
    assert presenter.project is not None
    assert presenter.project.exists()
    assert view.title == "proj"
    assert "создан" in view.messages[-1].lower()


def test_new_project_cancelled(view: FakeView, presenter: MainPresenter) -> None:
    view.next_new_project_dir = None
    presenter.on_new_project()
    assert presenter.project is None


def test_open_missing_project(
    view: FakeView, presenter: MainPresenter, tmp_path: Path
) -> None:
    view.next_open_project_dir = str(tmp_path / "empty")
    (tmp_path / "empty").mkdir()
    presenter.on_open_project()
    assert presenter.project is None
    assert view.errors


def test_open_existing_project(
    view: FakeView, presenter: MainPresenter, tmp_path: Path
) -> None:
    # Сначала создаём проект.
    root = tmp_path / "proj"
    view.next_new_project_dir = str(root)
    presenter.on_new_project()
    presenter.project.system_prompt.set_text("СИСТЕМА")  # type: ignore[union-attr]
    presenter.project.save()  # type: ignore[union-attr]

    # Затем открываем заново другим презентером.
    view2 = FakeView()
    presenter2 = MainPresenter(view2, presenter._fm)  # noqa: SLF001
    view2.next_open_project_dir = str(root)
    presenter2.on_open_project()
    assert view2.get_system_prompt() == "СИСТЕМА"


# --------------------------- сохранение ------------------------------- #

def test_save_collects_fields(
    view: FakeView, presenter: MainPresenter, tmp_path: Path
) -> None:
    view.next_new_project_dir = str(tmp_path / "proj")
    presenter.on_new_project()

    view.set_story_text("Мой рассказ.")
    view.set_system_prompt("Мой системный промпт.")
    presenter.on_save_project()

    assert presenter.project.story_text.text == "Мой рассказ."  # type: ignore[union-attr]
    assert presenter.project.system_prompt.text == "Мой системный промпт."  # type: ignore[union-attr]
    assert "сохранён" in view.messages[-1].lower()


# --------------------------- обработка ответа ------------------------- #

def test_process_response_full(
    view: FakeView, presenter: MainPresenter, tmp_path: Path
) -> None:
    view.next_new_project_dir = str(tmp_path / "proj")
    presenter.on_new_project()

    view.set_system_prompt("Ты писатель.")
    view.set_llm_response(
        "===STORY===\nГерой вышел.\n"
        "===LORE===\nГерой — рыцарь.\n"
        "===ILLUSTRATION===\nЗамок.\n"
        "===NEXT_PROMPT_HINTS===\nОпиши дорогу.\n"
    )
    presenter.on_process_response()

    # Текст рассказа обновлён в поле.
    assert "Герой вышел." in view.get_story_text()
    # Промпты иллюстраций отражены.
    assert "Замок." in view.get_illustration_prompts()
    # Сгенерирован новый промпт c системным промптом и подсказками.
    assert "Ты писатель." in view.get_generated_prompt()
    assert "Опиши дорогу." in view.get_generated_prompt()
    # Изменения сохранены на диск.
    assert "Ты писатель." in view.get_generated_prompt()
    assert "Опиши дорогу." in view.get_generated_prompt()
    assert presenter.project.illustrations.count() == 1  # type: ignore[union-attr]
    assert presenter.project.illustrations.count() == 1  # type: ignore[union-attr]


def test_process_empty_response(
    view: FakeView, presenter: MainPresenter, tmp_path: Path
) -> None:
    view.next_new_project_dir = str(tmp_path / "proj")
    presenter.on_new_project()
    view.set_llm_response("просто текст без маркеров")
    presenter.on_process_response()
    assert view.errors
    assert view.get_generated_prompt() == ""


# --------------------------- копирование ------------------------------ #

def test_copy_prompt(view: FakeView, presenter: MainPresenter) -> None:
    view.set_generated_prompt("PROMPT")
    presenter.on_copy_prompt()
    assert view.clipboard == "PROMPT"


def test_copy_prompt_empty(view: FakeView, presenter: MainPresenter) -> None:
    view.set_generated_prompt("   ")
    presenter.on_copy_prompt()
    assert view.errors
    assert view.clipboard == ""


def test_copy_illustration_prompt(view: FakeView, presenter: MainPresenter) -> None:
    view.set_illustration_prompts("IMG PROMPT")
    presenter.on_copy_illustration_prompt()
    assert view.clipboard == "IMG PROMPT"


def test_copy_illustration_prompt_empty(
    view: FakeView, presenter: MainPresenter
) -> None:
    view.set_illustration_prompts("")
    presenter.on_copy_illustration_prompt()
    assert view.errors


# --------------------------- добавление картинки ---------------------- #

def test_add_image(
    view: FakeView, presenter: MainPresenter, tmp_path: Path
) -> None:
    view.next_new_project_dir = str(tmp_path / "proj")
    presenter.on_new_project()

    view.set_story_text("Начало рассказа.")
    view.next_open_image = str(_fake_png(tmp_path))
    presenter.on_add_image()

    story = view.get_story_text()
    assert "Начало рассказа." in story
    assert "\\includegraphics" in story
    assert "illustrations/001.png" in story
    # Файл картинки скопирован в проект.
    assert presenter.project.layout.illustration_image_file(1).exists()  # type: ignore[union-attr]


def test_add_image_cancelled(
    view: FakeView, presenter: MainPresenter, tmp_path: Path
) -> None:
    view.next_new_project_dir = str(tmp_path / "proj")
    presenter.on_new_project()
    view.set_story_text("Текст.")
    view.next_open_image = None
    presenter.on_add_image()
    assert view.get_story_text() == "Текст."  # без изменений