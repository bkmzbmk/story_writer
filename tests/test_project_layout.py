"""Тесты ProjectLayout."""

from __future__ import annotations

from pathlib import Path

from app import config
from app.storage.project_layout import ProjectLayout


def test_root(tmp_path: Path) -> None:
    layout = ProjectLayout(tmp_path)
    assert layout.root == tmp_path


def test_file_paths(layout: ProjectLayout) -> None:
    assert layout.story_tex.name == config.STORY_FILENAME
    assert layout.info_md.name == config.INFO_FILENAME
    assert layout.system_prompt_md.name == config.SYSTEM_PROMPT_FILENAME
    assert layout.prompt_template_txt.name == config.PROMPT_TEMPLATE_FILENAME


def test_dir_paths(layout: ProjectLayout) -> None:
    assert layout.illustrations_dir.name == config.ILLUSTRATIONS_DIRNAME
    assert layout.prompt_history_dir.name == config.PROMPT_HISTORY_DIRNAME


def test_prompt_history_file_numbering(layout: ProjectLayout) -> None:
    path = layout.prompt_history_file(1)
    assert path.name == "0001_prompt.txt"
    assert path.parent == layout.prompt_history_dir


def test_prompt_history_file_large_number(layout: ProjectLayout) -> None:
    assert layout.prompt_history_file(42).name == "0042_prompt.txt"


def test_illustration_prompt_file(layout: ProjectLayout) -> None:
    path = layout.illustration_prompt_file(3)
    assert path.name == "003.txt"
    assert path.parent == layout.illustrations_dir


def test_illustration_image_file(layout: ProjectLayout) -> None:
    assert layout.illustration_image_file(3).name == "003.png"


def test_all_files_and_dirs(layout: ProjectLayout) -> None:
    assert len(layout.all_files()) == 4
    assert layout.root in layout.all_dirs()
    assert layout.illustrations_dir in layout.all_dirs()
    assert layout.prompt_history_dir in layout.all_dirs()