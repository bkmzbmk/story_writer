"""Шаблон промпта с плейсхолдерами вида {name}.

PromptTemplate подставляет значения из контекста в шаблон. Плейсхолдеры,
отсутствующие в контексте, остаются в тексте без изменений — это позволяет
безопасно хранить в шаблоне фигурные скобки (например, для LaTeX) и заметки.
Двойные скобки {{ и }} трактуются как экранированные одиночные { и }.
"""

from __future__ import annotations

import re

from app import config

# Плейсхолдер: одиночная { + идентификатор Python + одиночная }.
# Двойные скобки обрабатываются отдельно и сюда не попадают.
_PLACEHOLDER_RE = re.compile(r"\{([A-Za-z_][A-Za-z0-9_]*)\}")

# Временные маркеры для экранированных скобок (заведомо не встречаются в тексте).
_ESC_OPEN = "\x00OPEN\x00"
_ESC_CLOSE = "\x00CLOSE\x00"


class PromptTemplate:
    """Шаблон промпта. Хранит исходный текст и умеет его рендерить."""

    def __init__(self, template: str = "") -> None:
        self._template = template or ""

    @property
    def text(self) -> str:
        """Исходный текст шаблона."""
        return self._template

    def render(self, context: dict[str, str]) -> str:
        """Подставляет значения из context в плейсхолдеры {name}.

        Отсутствующие в context плейсхолдеры остаются без изменений.
        Экранированные скобки {{ }} превращаются в одиночные { }.
        """
        # 1. Прячем экранированные скобки, чтобы не мешали разбору.
        work = self._template.replace("{{", _ESC_OPEN).replace("}}", _ESC_CLOSE)

        # 2. Подставляем известные плейсхолдеры.
        def repl(match: re.Match[str]) -> str:
            name = match.group(1)
            if name in context:
                return str(context[name])
            return match.group(0)  # оставляем {name} как есть

        work = _PLACEHOLDER_RE.sub(repl, work)

        # 3. Возвращаем экранированные скобки как одиночные.
        return work.replace(_ESC_OPEN, "{").replace(_ESC_CLOSE, "}")

    def find_placeholders(self) -> list[str]:
        """Возвращает уникальные плейсхолдеры шаблона в порядке появления."""
        work = self._template.replace("{{", _ESC_OPEN).replace("}}", _ESC_CLOSE)
        seen: list[str] = []
        for match in _PLACEHOLDER_RE.finditer(work):
            name = match.group(1)
            if name not in seen:
                seen.append(name)
        return seen

    def unknown_placeholders(self) -> list[str]:
        """Плейсхолдеры шаблона, отсутствующие в config.ALL_PLACEHOLDERS."""
        return [
            name
            for name in self.find_placeholders()
            if name not in config.ALL_PLACEHOLDERS
        ]

    @classmethod
    def default(cls) -> "PromptTemplate":
        """Возвращает шаблон по умолчанию со всеми плейсхолдерами.

        В конце добавляется инструкция формата ответа, чтобы LLM размечала
        ответ маркерами, понятными ResponseParser.
        """
        text = (
            "{system_prompt}\n\n"
            "=== ЛОР И ЛИНИЯ ПОВЕСТВОВАНИЯ ===\n"
            "{lore}\n\n"
            "=== ПРЕДЫДУЩИЙ ТЕКСТ ===\n"
            "{last_text}\n\n"
            "=== ТЕКУЩАЯ ГЛАВА ===\n"
            "{chapter}\n\n"
            "=== ПОДСКАЗКИ ДЛЯ ПРОДОЛЖЕНИЯ ===\n"
            "{next_hints}\n\n"
            + config.RESPONSE_FORMAT_INSTRUCTION
        )
        return cls(text)