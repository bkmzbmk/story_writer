"""Тесты StoryProject."""

from __future__ import annotations

from app import config
from app.model.story_project import ProcessResult, StoryProject
from app.storage.file_manager import FileManager
from app.storage.project_layout import ProjectLayout


def _make(layout: ProjectLayout, file_manager: FileManager) -> StoryProject:
    return StoryProject(layout, file_manager)


# --------------------------- create / load / save --------------------- #

def test_create_makes_dirs_and_files(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    project = _make(layout, file_manager)
    project.create()
    assert layout.illustrations_dir.exists()
    assert layout.prompt_history_dir.exists()
    assert layout.story_tex.exists()
    assert layout.info_md.exists()
    assert layout.system_prompt_md.exists()
    assert layout.prompt_template_txt.exists()


def test_exists_false_before_create(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    assert _make(layout, file_manager).exists() is False


def test_exists_true_after_create(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    project = _make(layout, file_manager)
    project.create()
    assert project.exists() is True


def test_create_writes_default_template(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    project = _make(layout, file_manager)
    project.create()
    content = file_manager.read(layout.prompt_template_txt)
    assert "{system_prompt}" in content
    assert "{lore}" in content


def test_create_does_not_overwrite(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    file_manager.write(layout.story_tex, "Существующий текст.")
    project = _make(layout, file_manager)
    project.create()
    assert file_manager.read(layout.story_tex) == "Существующий текст."


def test_load_reads_all_parts(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    file_manager.write(layout.story_tex, "Рассказ.")
    file_manager.write(layout.info_md, "Лор.")
    file_manager.write(layout.system_prompt_md, "Система.")
    file_manager.write(layout.prompt_template_txt, "{lore}")

    project = _make(layout, file_manager)
    project.load()
    assert project.story_text.text == "Рассказ."
    assert project.lore.text == "Лор."
    assert project.system_prompt.text == "Система."
    assert project.prompt_template.text == "{lore}"


def test_save_persists_changes(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    project = _make(layout, file_manager)
    project.create()
    project.system_prompt.set_text("Новый системный промпт.")
    project.save()

    reloaded = _make(layout, file_manager)
    reloaded.load()
    assert reloaded.system_prompt.text == "Новый системный промпт."


# --------------------------- process_response ------------------------- #

def test_process_full_response(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    project = _make(layout, file_manager)
    project.create()
    raw = (
        "===STORY===\n"
        "Жил-был герой.\n"
        "===LORE===\n"
        "Мир: фэнтези.\n"
        "===ILLUSTRATION===\n"
        "Замок на закате.\n"
        "===ILLUSTRATION===\n"
        "Дракон над горами.\n"
        "===NEXT_PROMPT_HINTS===\n"
        "Опиши встречу с драконом.\n"
    )
    result = project.process_response(raw)

    assert isinstance(result, ProcessResult)
    assert result.story_added is True
    assert result.lore_updated is True
    assert result.illustrations_added == [1, 2]
    assert result.next_hints == "Опиши встречу с драконом."

    assert project.story_text.text == "Жил-был герой."
    assert project.lore.text == "Мир: фэнтези."
    assert project.illustrations.count() == 2
    assert project.illustrations.read_prompt(1) == "Замок на закате."


def test_process_empty_response(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    project = _make(layout, file_manager)
    project.create()
    result = project.process_response("мусор без маркеров")
    assert result.is_empty()
    assert project.story_text.is_empty()


def test_process_only_story(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    project = _make(layout, file_manager)
    project.create()
    result = project.process_response("===STORY===\nТолько текст.")
    assert result.story_added is True
    assert result.lore_updated is False
    assert result.illustrations_added == []
    assert not result.is_empty()


def test_process_accumulates_story(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    project = _make(layout, file_manager)
    project.create()
    project.process_response("===STORY===\nПервый фрагмент.")
    project.process_response("===STORY===\nВторой фрагмент.")
    assert project.story_text.text == "Первый фрагмент.\n\nВторой фрагмент."


def test_process_none(layout: ProjectLayout, file_manager: FileManager) -> None:
    project = _make(layout, file_manager)
    project.create()
    result = project.process_response(None)
    assert result.is_empty()


# --------------------------- build_prompt ----------------------------- #

def test_build_prompt_substitutes_context(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    project = _make(layout, file_manager)
    project.create()
    project.system_prompt.set_text("СИСТЕМА")
    project.lore.set_text("ЛОР")
    project.story_text.set_text("Абзац.")

    prompt = project.build_prompt(next_hints="ПОДСКАЗКА", chapter="Глава 1")
    assert "СИСТЕМА" in prompt
    assert "ЛОР" in prompt
    assert "Абзац." in prompt
    assert "ПОДСКАЗКА" in prompt
    assert "Глава 1" in prompt


def test_build_prompt_saves_to_history(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    project = _make(layout, file_manager)
    project.create()
    assert project.prompt_history.count() == 0
    project.build_prompt(next_hints="H")
    assert project.prompt_history.count() == 1


def test_build_prompt_no_history(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    project = _make(layout, file_manager)
    project.create()
    project.build_prompt(next_hints="H", save_to_history=False)
    assert project.prompt_history.count() == 0


def test_build_prompt_last_text_limit(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    project = _make(layout, file_manager)
    project.create()
    for i in range(1, 6):
        project.story_text.append(f"Абзац {i}.")

    prompt = project.build_prompt(last_text_paragraphs=2)
    assert "Абзац 5." in prompt
    assert "Абзац 4." in prompt
    assert "Абзац 1." not in prompt


def test_build_prompt_uses_config_default(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    project = _make(layout, file_manager)
    project.create()
    for i in range(1, 11):
        project.story_text.append(f"Абзац {i}.")

    prompt = project.build_prompt()
    # По умолчанию берём config.LAST_TEXT_PARAGRAPHS последних абзацев.
    kept = config.LAST_TEXT_PARAGRAPHS
    assert f"Абзац {10}." in prompt
    assert f"Абзац {10 - kept}." not in prompt


def test_build_prompt_uses_self_chapter(
    layout: ProjectLayout, file_manager: FileManager
) -> None:
    project = _make(layout, file_manager)
    project.create()
    project.chapter = "Глава из поля"
    prompt = project.build_prompt()
    assert "Глава из поля" in prompt


# --------------------------- интеграция ------------------------------- #

def test_full_cycle(layout: ProjectLayout, file_manager: FileManager) -> None:
    """process_response -> build_prompt со свежими hints."""
    project = _make(layout, file_manager)
    project.create()
    project.system_prompt.set_text("Ты писатель.")

    raw = (
        "===STORY===\nГерой вышел из дома.\n"
        "===LORE===\nГерой — рыцарь.\n"
        "===NEXT_PROMPT_HINTS===\nОпиши дорогу.\n"
    )
    result = project.process_response(raw)
    prompt = project.build_prompt(next_hints=result.next_hints)

    assert "Ты писатель." in prompt
    assert "Герой — рыцарь." in prompt
    assert "Герой вышел из дома." in prompt
    assert "Опиши дорогу." in prompt