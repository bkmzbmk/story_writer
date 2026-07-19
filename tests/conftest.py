"""Общие фикстуры pytest."""

from __future__ import annotations

from pathlib import Path

import pytest

from app.storage.file_manager import FileManager
from app.storage.project_layout import ProjectLayout


@pytest.fixture
def file_manager() -> FileManager:
    """Экземпляр FileManager с кодировкой по умолчанию."""
    return FileManager()


@pytest.fixture
def layout(tmp_path: Path) -> ProjectLayout:
    """ProjectLayout, указывающий на временную папку проекта."""
    return ProjectLayout(tmp_path / "my_story")