"""Точка входа Story Writer."""

from __future__ import annotations

from app.presenter.main_presenter import MainPresenter
from app.storage.file_manager import FileManager
from app.view.main_view import MainView


def main() -> None:
    view = MainView()
    # Презентер сам зарегистрируется во view (view.set_presenter в __init__).
    MainPresenter(view, FileManager())
    view.run()


if __name__ == "__main__":
    main()