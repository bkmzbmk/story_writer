"""Главное окно приложения (Tkinter) — реализация IMainView.

View ничего не знает о модели. По событиям (кнопки, меню) она вызывает методы
презентера, а презентер обновляет поля через set_*-методы. Раскладка:

┌──────────────────────────────────────────────────────────────┐
│ Меню: Файл | Правка | Справка                                  │
├───────────────────────────┬──────────────────────────────────┤
│                           │  Системный промпт                 │
│                           ├──────────────────────────────────┤
│  Текст рассказа           │  Ответ LLM                        │
│  (большое поле)           ├──────────────────────────────────┤
│                           │  Сгенерированный промпт           │
│                           ├──────────────────────────────────┤
│                           │  Промпты картинок                 │
├───────────────────────────┴──────────────────────────────────┤
│ [Обработать ответ LLM] [Копир. промпт] [Копир. промпт картинки]│
│ [Добавить картинку]                                            │
├────────────────────────────────────────────────────────────────┤
│ статус-строка                                                  │
└────────────────────────────────────────────────────────────────┘
"""

from __future__ import annotations

import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk
from typing import Optional

from app import config

#: Тег подсветки нового фрагмента рассказа.
_HIGHLIGHT_TAG = "new_fragment"
_HIGHLIGHT_COLOR = "#fff3b0"

_APP_TITLE = "Story Writer"
_ABOUT_TEXT = (
    "Story Writer\n\n"
    "Помощник для совместного написания иллюстрированного рассказа с LLM.\n"
    "MVP + Tkinter."
)


class MainView:
    """Главное окно (реализует IMainView структурно)."""

    def __init__(self, root: Optional[tk.Tk] = None) -> None:
        self._root = root or tk.Tk()
        self._presenter: object | None = None

        self._root.title(_APP_TITLE)
        self._root.geometry("1200x750")
        self._root.minsize(900, 600)

        self._build_menu()
        self._build_body()
        self._build_buttons()
        self._build_statusbar()

    # ------------------------------------------------------------------ #
    # Построение интерфейса
    # ------------------------------------------------------------------ #

    def _build_menu(self) -> None:
        menubar = tk.Menu(self._root)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(
            label="Новый проект", command=self._on_new_project
        )
        file_menu.add_command(
            label="Открыть проект", command=self._on_open_project
        )
        file_menu.add_command(
            label="Сохранить проект", command=self._on_save_project
        )
        file_menu.add_separator()
        file_menu.add_command(label="Выход", command=self._root.destroy)
        menubar.add_cascade(label="Файл", menu=file_menu)

        edit_menu = tk.Menu(menubar, tearoff=0)
        edit_menu.add_command(
            label="Обработать ответ LLM", command=self._on_process
        )
        edit_menu.add_command(
            label="Добавить картинку", command=self._on_add_image
        )
        menubar.add_cascade(label="Правка", menu=edit_menu)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="О программе", command=self._on_about)
        menubar.add_cascade(label="Справка", menu=help_menu)

        self._root.config(menu=menubar)

    def _build_body(self) -> None:
        body = ttk.Frame(self._root, padding=6)
        body.pack(fill=tk.BOTH, expand=True)

        paned = ttk.PanedWindow(body, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True)

        # --- Левая колонка: текст рассказа ---
        left = ttk.LabelFrame(paned, text="Текст рассказа", padding=4)
        self._story_text = scrolledtext.ScrolledText(
            left, wrap=tk.WORD, undo=True, font=("Consolas", 11)
        )
        self._story_text.pack(fill=tk.BOTH, expand=True)
        self._story_text.tag_configure(
            _HIGHLIGHT_TAG, background=_HIGHLIGHT_COLOR
        )
        paned.add(left, weight=3)

        # --- Правая колонка: остальные поля ---
        right = ttk.Frame(paned)
        paned.add(right, weight=2)

        self._system_prompt = self._add_labeled_text(
            right, "Системный промпт", height=6
        )
        self._llm_response = self._add_labeled_text(
            right, "Ответ LLM", height=10
        )
        self._generated_prompt = self._add_labeled_text(
            right, "Сгенерированный промпт", height=10
        )
        self._illustration_prompts = self._add_labeled_text(
            right, "Промпты картинок", height=6
        )

    @staticmethod
    def _add_labeled_text(
        parent: tk.Widget, label: str, height: int
    ) -> scrolledtext.ScrolledText:
        """Добавляет подписанное многострочное поле в родителя (pack)."""
        frame = ttk.LabelFrame(parent, text=label, padding=4)
        frame.pack(fill=tk.BOTH, expand=True, pady=(0, 4))
        widget = scrolledtext.ScrolledText(
            frame, wrap=tk.WORD, height=height, undo=True, font=("Consolas", 10)
        )
        widget.pack(fill=tk.BOTH, expand=True)
        return widget

    def _build_buttons(self) -> None:
        bar = ttk.Frame(self._root, padding=(6, 0, 6, 6))
        bar.pack(fill=tk.X)

        ttk.Button(
            bar, text="Обработать ответ LLM", command=self._on_process
        ).pack(side=tk.LEFT, padx=2)
        ttk.Button(
            bar, text="Копировать промпт", command=self._on_copy_prompt
        ).pack(side=tk.LEFT, padx=2)
        ttk.Button(
            bar,
            text="Копировать промпт картинки",
            command=self._on_copy_illustration_prompt,
        ).pack(side=tk.LEFT, padx=2)
        ttk.Button(
            bar, text="Добавить картинку", command=self._on_add_image
        ).pack(side=tk.LEFT, padx=2)
        ttk.Button(
            bar, text="Сгенерировать промпт", command=self._on_generate_prompt
        ).pack(side=tk.LEFT, padx=2)

    def _build_statusbar(self) -> None:
        self._status = tk.StringVar(value="Готово.")
        status = ttk.Label(
            self._root, textvariable=self._status, anchor=tk.W,
            relief=tk.SUNKEN, padding=(6, 2)
        )
        status.pack(fill=tk.X, side=tk.BOTTOM)

    # ------------------------------------------------------------------ #
    # Проброс событий в презентер (безопасно, если презентер не задан)
    # ------------------------------------------------------------------ #

    def _call(self, method_name: str) -> None:
        if self._presenter is None:
            return
        method = getattr(self._presenter, method_name, None)
        if callable(method):
            method()

    def _on_new_project(self) -> None:
        self._call("on_new_project")

    def _on_open_project(self) -> None:
        self._call("on_open_project")

    def _on_save_project(self) -> None:
        self._call("on_save_project")

    def _on_process(self) -> None:
        self._call("on_process_response")

    def _on_copy_prompt(self) -> None:
        self._call("on_copy_prompt")

    def _on_copy_illustration_prompt(self) -> None:
        self._call("on_copy_illustration_prompt")

    def _on_add_image(self) -> None:
        self._call("on_add_image")

    def _on_about(self) -> None:
        messagebox.showinfo("О программе", _ABOUT_TEXT, parent=self._root)

    def _on_generate_prompt(self) -> None:
        self._call("on_generate_prompt")

    # ------------------------------------------------------------------ #
    # Вспомогательное: работа с текстовыми виджетами
    # ------------------------------------------------------------------ #

    @staticmethod
    def _get_text(widget: scrolledtext.ScrolledText) -> str:
        # Tk добавляет завершающий "\n" — убираем его.
        return widget.get("1.0", tk.END).rstrip("\n")

    @staticmethod
    def _set_text(widget: scrolledtext.ScrolledText, text: str) -> None:
        widget.delete("1.0", tk.END)
        widget.insert("1.0", text)

    # ================================================================== #
    # РЕАЛИЗАЦИЯ IMainView
    # ================================================================== #

    def set_presenter(self, presenter: object) -> None:
        self._presenter = presenter

    def set_title(self, title: str) -> None:
        suffix = f" — {title}" if title else ""
        self._root.title(f"{_APP_TITLE}{suffix}")

    # --- рассказ ---
    def get_story_text(self) -> str:
        return self._get_text(self._story_text)

    def set_story_text(self, text: str) -> None:
        self._story_text.tag_remove(_HIGHLIGHT_TAG, "1.0", tk.END)
        self._set_text(self._story_text, text)

    def highlight_new_fragment(self, start_index: int, end_index: int) -> None:
        self._story_text.tag_remove(_HIGHLIGHT_TAG, "1.0", tk.END)
        try:
            start = f"1.0 + {int(start_index)} chars"
            end = f"1.0 + {int(end_index)} chars"
            self._story_text.tag_add(_HIGHLIGHT_TAG, start, end)
            self._story_text.see(start)
        except tk.TclError:
            # Индексы вне диапазона — молча игнорируем (подсветка не критична).
            pass

    # --- ответ LLM ---
    def get_llm_response(self) -> str:
        return self._get_text(self._llm_response)

    def set_llm_response(self, text: str) -> None:
        self._set_text(self._llm_response, text)

    # --- сгенерированный промпт ---
    def get_generated_prompt(self) -> str:
        return self._get_text(self._generated_prompt)

    def set_generated_prompt(self, text: str) -> None:
        self._set_text(self._generated_prompt, text)

    # --- системный промпт ---
    def get_system_prompt(self) -> str:
        return self._get_text(self._system_prompt)

    def set_system_prompt(self, text: str) -> None:
        self._set_text(self._system_prompt, text)

    # --- промпты иллюстраций ---
    def get_illustration_prompts(self) -> str:
        return self._get_text(self._illustration_prompts)

    def set_illustration_prompts(self, text: str) -> None:
        self._set_text(self._illustration_prompts, text)

    # --- буфер обмена ---
    def copy_to_clipboard(self, text: str) -> None:
        self._root.clipboard_clear()
        self._root.clipboard_append(text)
        self._root.update_idletasks()  # зафиксировать буфер

    # --- диалоги ---
    def ask_new_project_dir(self) -> str | None:
        path = filedialog.askdirectory(
            parent=self._root, title="Выберите папку для нового проекта"
        )
        return path or None

    def ask_open_project_dir(self) -> str | None:
        path = filedialog.askdirectory(
            parent=self._root, title="Выберите папку проекта"
        )
        return path or None

    def ask_open_image(self) -> str | None:
        path = filedialog.askopenfilename(
            parent=self._root,
            title="Выберите изображение",
            filetypes=[
                ("Изображения PNG", "*.png"),
                ("Все файлы", "*.*"),
            ],
        )
        return path or None

    # --- уведомления ---
    def show_message(self, message: str) -> None:
        self._status.set(message)

    def show_error(self, message: str) -> None:
        self._status.set(f"Ошибка: {message}")
        messagebox.showerror("Ошибка", message, parent=self._root)

    # ------------------------------------------------------------------ #
    # Запуск
    # ------------------------------------------------------------------ #

    @property
    def root(self) -> tk.Tk:
        return self._root

    def run(self) -> None:
        """Запускает главный цикл Tkinter."""
        self._root.mainloop()