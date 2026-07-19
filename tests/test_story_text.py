"""Тесты StoryText."""

from __future__ import annotations

from app.model.story_text import StoryText
from app.storage.file_manager import FileManager
from app.storage.project_layout import ProjectLayout


def _make(layout: ProjectLayout, file_manager: FileManager) -> StoryText:
    return StoryText(layout, file_manager)


def test_initial_empty(layout: ProjectLayout, file_manager: FileManager) -> None:
    st = _make(layout, file_manager)
    assert st.text == ""
    assert st.is_empty()


def test_load_missing_file(layout: ProjectLayout, file_manager: FileManager) -> None:
    st = _make(layout, file_manager)
    st.load()
    assert st.text == ""


def test_append_first_fragment(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    st = _make(layout, file_manager)
    st.append("Начало рассказа.")
    assert st.text == "Начало рассказа."
    assert not st.is_empty()


def test_append_creates_file(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    st = _make(layout, file_manager)
    st.append("Текст.")
    assert layout.story_tex.exists()
    assert file_manager.read(layout.story_tex) == "Текст."


def test_append_multiple(layout: ProjectLayout, file_manager: FileManager) -> None:
    st = _make(layout, file_manager)
    st.append("Абзац 1.")
    st.append("Абзац 2.")
    assert st.text == "Абзац 1.\n\nАбзац 2."


def test_append_empty_ignored(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    st = _make(layout, file_manager)
    st.append("Текст.")
    st.append("   ")
    st.append("")
    assert st.text == "Текст."


def test_append_strips_fragment(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    st = _make(layout, file_manager)
    st.append("  \n  Текст с пробелами.  \n  ")
    assert st.text == "Текст с пробелами."


def test_save_and_reload(layout: ProjectLayout, file_manager: FileManager) -> None:
    st = _make(layout, file_manager)
    st.append("Сохранённый текст.")

    st2 = _make(layout, file_manager)
    st2.load()
    assert st2.text == "Сохранённый текст."


def test_set_text(layout: ProjectLayout, file_manager: FileManager) -> None:
    st = _make(layout, file_manager)
    st.append("Старый.")
    st.set_text("Совсем новый текст.")
    assert st.text == "Совсем новый текст."
    assert file_manager.read(layout.story_tex) == "Совсем новый текст."


def test_paragraphs(layout: ProjectLayout, file_manager: FileManager) -> None:
    st = _make(layout, file_manager)
    st.append("Первый.")
    st.append("Второй.")
    st.append("Третий.")
    assert st.paragraphs() == ["Первый.", "Второй.", "Третий."]


def test_paragraphs_empty(layout: ProjectLayout, file_manager: FileManager) -> None:
    st = _make(layout, file_manager)
    assert st.paragraphs() == []


def test_last_paragraphs(layout: ProjectLayout, file_manager: FileManager) -> None:
    st = _make(layout, file_manager)
    for i in range(1, 6):
        st.append(f"Абзац {i}.")
    result = st.last_paragraphs(2)
    assert result == "Абзац 4.\n\nАбзац 5."


def test_last_paragraphs_more_than_available(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    st = _make(layout, file_manager)
    st.append("Единственный.")
    assert st.last_paragraphs(10) == "Единственный."


def test_last_paragraphs_zero(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    st = _make(layout, file_manager)
    st.append("Текст.")
    assert st.last_paragraphs(0) == ""


def test_last_paragraphs_negative(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    st = _make(layout, file_manager)
    st.append("Текст.")
    assert st.last_paragraphs(-3) == ""


def test_latex_content_preserved(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    st = _make(layout, file_manager)
    st.append(r"\section{Глава} Текст с \textbf{разметкой}.")
    st.load()
    assert r"\section{Глава}" in st.text