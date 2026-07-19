"""Санити-тесты для app/config.py."""

from app import config


def test_all_markers_are_unique() -> None:
    """Маркеры секций не должны дублироваться."""
    assert len(config.ALL_MARKERS) == len(set(config.ALL_MARKERS))


def test_all_markers_listed() -> None:
    """ALL_MARKERS содержит именно объявленные маркеры."""
    expected = {
        config.MARKER_STORY,
        config.MARKER_LORE,
        config.MARKER_ILLUSTRATION,
        config.MARKER_NEXT_HINTS,
    }
    assert set(config.ALL_MARKERS) == expected


def test_all_placeholders_are_unique() -> None:
    """Плейсхолдеры шаблона не должны дублироваться."""
    assert len(config.ALL_PLACEHOLDERS) == len(set(config.ALL_PLACEHOLDERS))


def test_filenames_have_extensions() -> None:
    """Проверяем, что имена файлов не пустые и содержат расширение."""
    filenames = [
        config.STORY_FILENAME,
        config.INFO_FILENAME,
        config.SYSTEM_PROMPT_FILENAME,
        config.PROMPT_TEMPLATE_FILENAME,
    ]
    for name in filenames:
        assert name
        assert "." in name


def test_num_widths_are_positive() -> None:
    """Ширина нумерации должна быть положительной."""
    assert config.PROMPT_HISTORY_NUM_WIDTH > 0
    assert config.ILLUSTRATION_NUM_WIDTH > 0