"""Тесты FileManager."""

from __future__ import annotations

from pathlib import Path

import pytest

from app.storage.file_manager import FileManager


def test_write_and_read(file_manager: FileManager, tmp_path: Path) -> None:
    path = tmp_path / "note.txt"
    file_manager.write(path, "привет")
    assert file_manager.read(path) == "привет"


def test_write_creates_parent_dirs(file_manager: FileManager, tmp_path: Path) -> None:
    path = tmp_path / "a" / "b" / "c.txt"
    file_manager.write(path, "данные")
    assert path.exists()
    assert file_manager.read(path) == "данные"


def test_write_overwrites(file_manager: FileManager, tmp_path: Path) -> None:
    path = tmp_path / "f.txt"
    file_manager.write(path, "старое")
    file_manager.write(path, "новое")
    assert file_manager.read(path) == "новое"


def test_append(file_manager: FileManager, tmp_path: Path) -> None:
    path = tmp_path / "log.txt"
    file_manager.append(path, "строка1\n")
    file_manager.append(path, "строка2\n")
    assert file_manager.read(path) == "строка1\nстрока2\n"


def test_append_creates_file(file_manager: FileManager, tmp_path: Path) -> None:
    path = tmp_path / "new.txt"
    file_manager.append(path, "текст")
    assert path.exists()


def test_read_missing_raises(file_manager: FileManager, tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        file_manager.read(tmp_path / "нет.txt")


def test_read_or_default(file_manager: FileManager, tmp_path: Path) -> None:
    assert file_manager.read_or_default(tmp_path / "нет.txt", "дефолт") == "дефолт"


def test_read_or_default_existing(file_manager: FileManager, tmp_path: Path) -> None:
    path = tmp_path / "есть.txt"
    file_manager.write(path, "содержимое")
    assert file_manager.read_or_default(path, "дефолт") == "содержимое"


def test_exists(file_manager: FileManager, tmp_path: Path) -> None:
    path = tmp_path / "x.txt"
    assert not file_manager.exists(path)
    file_manager.write(path, "")
    assert file_manager.exists(path)


def test_ensure_dir(file_manager: FileManager, tmp_path: Path) -> None:
    d = tmp_path / "dir1" / "dir2"
    file_manager.ensure_dir(d)
    assert d.is_dir()


def test_list_files_empty_for_missing_dir(
    file_manager: FileManager, tmp_path: Path
) -> None:
    assert file_manager.list_files(tmp_path / "нет") == []


def test_list_files_sorted(file_manager: FileManager, tmp_path: Path) -> None:
    file_manager.write(tmp_path / "b.txt", "")
    file_manager.write(tmp_path / "a.txt", "")
    file_manager.ensure_dir(tmp_path / "subdir")  # папка не должна попасть
    files = file_manager.list_files(tmp_path, "*.txt")
    assert [p.name for p in files] == ["a.txt", "b.txt"]