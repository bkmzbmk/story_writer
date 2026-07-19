"""Разбор ответа LLM на секции по маркерам.

Ответ LLM размечен маркерами из config (===STORY===, ===LORE===,
===ILLUSTRATION===, ===NEXT_PROMPT_HINTS===). ResponseParser превращает
сырой текст в структуру ParsedResponse, готовую к раскладке по файлам.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from app import config


@dataclass(frozen=True)
class ParsedResponse:
    """Структурированный результат разбора ответа LLM.

    :param story_addition: новый фрагмент рассказа (может быть пустым).
    :param lore_updates: обновления лора / линии повествования.
    :param illustration_prompts: список промптов для иллюстраций (может быть пуст).
    :param next_hints: подсказки для генерации следующего промпта.
    :param raw: исходный необработанный ответ.
    """

    story_addition: str = ""
    lore_updates: str = ""
    illustration_prompts: list[str] = field(default_factory=list)
    next_hints: str = ""
    raw: str = ""

    def is_empty(self) -> bool:
        """True, если ни одна значимая секция не заполнена."""
        return not (
            self.story_addition
            or self.lore_updates
            or self.illustration_prompts
            or self.next_hints
        )


class ResponseParser:
    """Разбирает сырой ответ LLM на секции по маркерам на отдельных строках."""

    def parse(self, raw_response: str) -> ParsedResponse:
        """Разбирает текст ответа и возвращает ParsedResponse.

        Текст до первого маркера игнорируется. Секция ILLUSTRATION может
        повторяться — каждый непустой блок становится отдельным промптом.
        """
        raw = raw_response if raw_response is not None else ""

        # Собираем содержимое секций. Для повторяемых секций — список блоков.
        sections: dict[str, list[str]] = {marker: [] for marker in config.ALL_MARKERS}

        current_marker: str | None = None
        current_lines: list[str] = []

        def flush() -> None:
            """Сохраняет накопленный блок в соответствующую секцию."""
            if current_marker is not None:
                text = "\n".join(current_lines).strip()
                sections[current_marker].append(text)

        for line in raw.splitlines():
            marker = line.strip()
            if marker in sections:
                flush()
                current_marker = marker
                current_lines = []
            elif current_marker is not None:
                current_lines.append(line)
        flush()

        return ParsedResponse(
            story_addition=self._join(sections[config.MARKER_STORY]),
            lore_updates=self._join(sections[config.MARKER_LORE]),
            illustration_prompts=[
                block for block in sections[config.MARKER_ILLUSTRATION] if block
            ],
            next_hints=self._join(sections[config.MARKER_NEXT_HINTS]),
            raw=raw,
        )

    @staticmethod
    def _join(blocks: list[str]) -> str:
        """Склеивает несколько блоков одной секции (если маркер повторялся)."""
        return "\n\n".join(block for block in blocks if block).strip()