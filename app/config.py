"""Централизованные константы проекта Story Writer.

Здесь собраны все «магические строки»: имена файлов и папок внутри проекта
рассказа, маркеры секций в ответе LLM и плейсхолдеры шаблона промпта.
Изменение значения в этом файле не должно требовать правок в других модулях.
"""

from __future__ import annotations

# --- Кодировка файлов ---------------------------------------------------------

ENCODING: str = "utf-8"

# --- Имена файлов внутри проекта рассказа ------------------------------------

STORY_FILENAME: str = "story.tex"
INFO_FILENAME: str = "info.md"
SYSTEM_PROMPT_FILENAME: str = "system_prompt.md"
PROMPT_TEMPLATE_FILENAME: str = "prompt_template.txt"

# --- Имена папок внутри проекта рассказа -------------------------------------

ILLUSTRATIONS_DIRNAME: str = "illustrations"
PROMPT_HISTORY_DIRNAME: str = "prompt_history"

# --- Маркеры секций в ответе LLM ---------------------------------------------
# Формат разметки ответа модели. Каждая секция начинается со своего маркера
# на отдельной строке. Секция ILLUSTRATION может повторяться несколько раз.

MARKER_STORY: str = "===STORY==="
MARKER_LORE: str = "===LORE==="
MARKER_ILLUSTRATION: str = "===ILLUSTRATION==="
MARKER_NEXT_HINTS: str = "===NEXT_PROMPT_HINTS==="

# Полный упорядоченный список маркеров (удобно для парсера).
ALL_MARKERS: tuple[str, ...] = (
    MARKER_STORY,
    MARKER_LORE,
    MARKER_ILLUSTRATION,
    MARKER_NEXT_HINTS,
)

# --- Плейсхолдеры шаблона промпта --------------------------------------------
# Используются в prompt_template.txt в фигурных скобках, например: {lore}

PLACEHOLDER_SYSTEM_PROMPT: str = "system_prompt"
PLACEHOLDER_LORE: str = "lore"
PLACEHOLDER_LAST_TEXT: str = "last_text"
PLACEHOLDER_CHAPTER: str = "chapter"
PLACEHOLDER_NEXT_HINTS: str = "next_hints"

ALL_PLACEHOLDERS: tuple[str, ...] = (
    PLACEHOLDER_SYSTEM_PROMPT,
    PLACEHOLDER_LORE,
    PLACEHOLDER_LAST_TEXT,
    PLACEHOLDER_CHAPTER,
    PLACEHOLDER_NEXT_HINTS,
)

# --- Нумерация файлов истории промптов ---------------------------------------

PROMPT_HISTORY_PREFIX: str = ""          # префикс имени файла промпта
PROMPT_HISTORY_SUFFIX: str = "_prompt"   # суффикс перед расширением
PROMPT_HISTORY_EXT: str = ".txt"
PROMPT_HISTORY_NUM_WIDTH: int = 4        # ширина номера: 0001, 0002, ...

# --- Нумерация иллюстраций ----------------------------------------------------

ILLUSTRATION_NUM_WIDTH: int = 3          # 001, 002, ...
ILLUSTRATION_PROMPT_EXT: str = ".txt"
ILLUSTRATION_IMAGE_EXT: str = ".png"

# --- Сборка промпта ---
#: Сколько последних абзацев рассказа подставлять в плейсхолдер {last_text}.
LAST_TEXT_PARAGRAPHS = 3


# --- Вставка иллюстраций в LaTeX ---
#: Плейсхолдер пути внутри шаблона иллюстрации (заменяется через str.replace,
#: чтобы фигурные скобки LaTeX не конфликтовали со str.format).
ILLUSTRATION_PATH_PLACEHOLDER: str = "%PATH%"

#: Шаблон LaTeX-блока для вставки картинки в story.tex.
#: %PATH% — относительный путь к png от корня проекта (illustrations/NNN.png).
ILLUSTRATION_LATEX_TEMPLATE: str = (
    "\\begin{figure}[h]\n"
    "  \\centering\n"
    "  \\includegraphics[width=0.8\\textwidth]{%PATH%}\n"
    "  \\caption{}\n"
    "\\end{figure}"
)

#: Разделитель между промптами иллюстраций в поле view.
ILLUSTRATION_PROMPTS_SEPARATOR: str = "\n\n---\n\n"

# --- Инструкция формата ответа для LLM ---------------------------------------
#: Заголовки-подписи для секций (человекочитаемые пояснения к маркерам).
#: Собирается в текст инструкции, которая вставляется в промпт, чтобы LLM
#: размечала ответ ровно теми маркерами, которые понимает ResponseParser.
RESPONSE_FORMAT_INSTRUCTION: str = (
    "=== ФОРМАТ ОТВЕТА (СТРОГО СОБЛЮДАТЬ) ===\n"
    "Ответ раздели на секции. Каждый маркер — на ОТДЕЛЬНОЙ строке, без изменений.\n"
    "Порядок секций сохраняй. Пустую секцию можно опустить.\n"
    "\n"
    f"{MARKER_STORY}\n"
    "Текст новой главы/фрагмента рассказа (только художественный текст, без\n"
    "пояснений). Можно использовать LaTeX-разметку.\n"
    "\n"
    f"{MARKER_LORE}\n"
    "Новые факты для Кодекса мира: имена, названия, детали быта, технологии —\n"
    "кратко, по пунктам. Только то, что стоит запомнить на будущее.\n"
    "\n"
    f"{MARKER_ILLUSTRATION}\n"
    "Промпт для генератора картинок (nano banana) на английском: одна сцена из\n"
    "написанной главы. Повтори этот маркер несколько раз, если сцен несколько.\n"
    "\n"
    f"{MARKER_NEXT_HINTS}\n"
    "2-3 варианта развития сюжета и подсказки для следующей главы.\n"
)