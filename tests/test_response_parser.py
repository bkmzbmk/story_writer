"""Тесты ResponseParser."""

from __future__ import annotations

import pytest

from app import config
from app.model.response_parser import ParsedResponse, ResponseParser


@pytest.fixture
def parser() -> ResponseParser:
    return ResponseParser()


def _make(story: str = "", lore: str = "", illus: str = "", hints: str = "") -> str:
    """Собирает корректный размеченный ответ из частей."""
    parts = [
        config.MARKER_STORY,
        story,
        config.MARKER_LORE,
        lore,
        config.MARKER_ILLUSTRATION,
        illus,
        config.MARKER_NEXT_HINTS,
        hints,
    ]
    return "\n".join(parts)


def test_full_response(parser: ResponseParser) -> None:
    raw = _make(
        story="Жил-был герой.",
        lore="Герой: храбрый.",
        illus="Портрет героя в лесу.",
        hints="Дальше — встреча с драконом.",
    )
    result = parser.parse(raw)
    assert result.story_addition == "Жил-был герой."
    assert result.lore_updates == "Герой: храбрый."
    assert result.illustration_prompts == ["Портрет героя в лесу."]
    assert result.next_hints == "Дальше — встреча с драконом."
    assert result.raw == raw


def test_returns_parsed_response(parser: ResponseParser) -> None:
    assert isinstance(parser.parse(""), ParsedResponse)


def test_empty_input(parser: ResponseParser) -> None:
    result = parser.parse("")
    assert result.is_empty()
    assert result.illustration_prompts == []


def test_none_input(parser: ResponseParser) -> None:
    result = parser.parse(None)  # type: ignore[arg-type]
    assert result.is_empty()
    assert result.raw == ""


def test_text_before_first_marker_ignored(parser: ResponseParser) -> None:
    raw = "Вот мой ответ:\n" + config.MARKER_STORY + "\nТекст рассказа."
    result = parser.parse(raw)
    assert result.story_addition == "Текст рассказа."


def test_only_story_section(parser: ResponseParser) -> None:
    raw = config.MARKER_STORY + "\nТолько рассказ."
    result = parser.parse(raw)
    assert result.story_addition == "Только рассказ."
    assert result.lore_updates == ""
    assert result.illustration_prompts == []


def test_multiple_illustrations(parser: ResponseParser) -> None:
    raw = "\n".join(
        [
            config.MARKER_ILLUSTRATION,
            "Картинка 1.",
            config.MARKER_ILLUSTRATION,
            "Картинка 2.",
        ]
    )
    result = parser.parse(raw)
    assert result.illustration_prompts == ["Картинка 1.", "Картинка 2."]


def test_empty_illustration_block_skipped(parser: ResponseParser) -> None:
    raw = "\n".join(
        [
            config.MARKER_ILLUSTRATION,
            "",
            config.MARKER_ILLUSTRATION,
            "Реальный промпт.",
        ]
    )
    result = parser.parse(raw)
    assert result.illustration_prompts == ["Реальный промпт."]


def test_content_is_stripped(parser: ResponseParser) -> None:
    raw = config.MARKER_STORY + "\n\n\n   Текст.   \n\n\n"
    result = parser.parse(raw)
    assert result.story_addition == "Текст."


def test_multiline_content_preserved(parser: ResponseParser) -> None:
    raw = config.MARKER_STORY + "\nСтрока 1.\nСтрока 2.\n\nАбзац 2."
    result = parser.parse(raw)
    assert result.story_addition == "Строка 1.\nСтрока 2.\n\nАбзац 2."


def test_marker_inside_text_only_when_alone_on_line(parser: ResponseParser) -> None:
    # Маркер как часть строки НЕ должен восприниматься как разделитель.
    raw = config.MARKER_STORY + "\nСлово ===LORE=== внутри строки."
    result = parser.parse(raw)
    assert result.story_addition == "Слово ===LORE=== внутри строки."
    assert result.lore_updates == ""


def test_marker_with_surrounding_whitespace(parser: ResponseParser) -> None:
    # Маркер с пробелами по краям строки всё равно распознаётся.
    raw = "   " + config.MARKER_STORY + "   \nТекст."
    result = parser.parse(raw)
    assert result.story_addition == "Текст."


def test_sections_out_of_order(parser: ResponseParser) -> None:
    raw = "\n".join(
        [
            config.MARKER_LORE,
            "Лор.",
            config.MARKER_STORY,
            "Рассказ.",
        ]
    )
    result = parser.parse(raw)
    assert result.lore_updates == "Лор."
    assert result.story_addition == "Рассказ."


def test_repeated_story_sections_joined(parser: ResponseParser) -> None:
    raw = "\n".join(
        [
            config.MARKER_STORY,
            "Часть А.",
            config.MARKER_STORY,
            "Часть Б.",
        ]
    )
    result = parser.parse(raw)
    assert result.story_addition == "Часть А.\n\nЧасть Б."


def test_is_empty_false_when_something_present(parser: ResponseParser) -> None:
    raw = config.MARKER_LORE + "\nЕсть лор."
    assert not parser.parse(raw).is_empty()