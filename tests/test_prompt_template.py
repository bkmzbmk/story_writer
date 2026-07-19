"""Тесты PromptTemplate."""

from __future__ import annotations

from app import config
from app.model.prompt_template import PromptTemplate


def test_render_simple() -> None:
    tpl = PromptTemplate("Привет, {lore}!")
    assert tpl.render({"lore": "мир"}) == "Привет, мир!"


def test_render_multiple_placeholders() -> None:
    tpl = PromptTemplate("{chapter}: {last_text}")
    result = tpl.render({"chapter": "Глава 1", "last_text": "текст"})
    assert result == "Глава 1: текст"


def test_missing_placeholder_kept() -> None:
    tpl = PromptTemplate("Есть {lore}, нет {chapter}.")
    result = tpl.render({"lore": "значение"})
    assert result == "Есть значение, нет {chapter}."


def test_empty_context_keeps_all() -> None:
    tpl = PromptTemplate("{lore} и {chapter}")
    assert tpl.render({}) == "{lore} и {chapter}"


def test_repeated_placeholder() -> None:
    tpl = PromptTemplate("{lore}-{lore}")
    assert tpl.render({"lore": "X"}) == "X-X"


def test_escaped_braces() -> None:
    tpl = PromptTemplate("\\section{{Заголовок}} и {lore}")
    result = tpl.render({"lore": "текст"})
    assert result == "\\section{Заголовок} и текст"


def test_latex_braces_not_treated_as_placeholder() -> None:
    # Одиночные скобки с не-идентификатором внутри не считаются плейсхолдером.
    tpl = PromptTemplate("\\textbf{жирный} {lore}")
    result = tpl.render({"lore": "L"})
    # {жирный} — кириллица, не входит в [A-Za-z_], значит остаётся как есть.
    assert result == "\\textbf{жирный} L"


def test_placeholder_like_but_with_digits_start_ignored() -> None:
    # {1abc} не идентификатор — не плейсхолдер.
    tpl = PromptTemplate("{1abc} {lore}")
    assert tpl.render({"lore": "L", "1abc": "X"}) == "{1abc} L"


def test_find_placeholders_order_and_unique() -> None:
    tpl = PromptTemplate("{lore} {chapter} {lore} {system_prompt}")
    assert tpl.find_placeholders() == ["lore", "chapter", "system_prompt"]


def test_find_placeholders_empty() -> None:
    assert PromptTemplate("нет плейсхолдеров").find_placeholders() == []


def test_find_placeholders_ignores_escaped() -> None:
    tpl = PromptTemplate("{{lore}} {chapter}")
    assert tpl.find_placeholders() == ["chapter"]


def test_unknown_placeholders() -> None:
    tpl = PromptTemplate("{lore} {выдуманный} {foo}")
    # {выдуманный} — кириллица, не распознаётся как плейсхолдер вообще;
    # {foo} — латиница, распознаётся, но не в списке известных.
    assert tpl.unknown_placeholders() == ["foo"]


def test_no_unknown_placeholders() -> None:
    tpl = PromptTemplate("{lore} {chapter}")
    assert tpl.unknown_placeholders() == []


def test_text_property() -> None:
    tpl = PromptTemplate("исходник")
    assert tpl.text == "исходник"


def test_empty_template() -> None:
    tpl = PromptTemplate("")
    assert tpl.render({"lore": "X"}) == ""
    assert tpl.text == ""


def test_none_template_treated_as_empty() -> None:
    tpl = PromptTemplate(None)  # type: ignore[arg-type]
    assert tpl.text == ""
    assert tpl.render({}) == ""


def test_default_template_contains_all_placeholders() -> None:
    tpl = PromptTemplate.default()
    found = tpl.find_placeholders()
    for placeholder in config.ALL_PLACEHOLDERS:
        assert placeholder in found


def test_default_template_has_no_unknown() -> None:
    assert PromptTemplate.default().unknown_placeholders() == []


def test_default_render_fills_everything() -> None:
    tpl = PromptTemplate.default()
    context = {p: f"[{p}]" for p in config.ALL_PLACEHOLDERS}
    result = tpl.render(context)
    for placeholder in config.ALL_PLACEHOLDERS:
        assert f"[{placeholder}]" in result
    # После рендера не должно остаться известных плейсхолдеров.
    assert "{system_prompt}" not in result
    assert "{lore}" not in result