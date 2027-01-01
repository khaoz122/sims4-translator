# -*- coding: utf-8 -*-

import os
import sys


def _prepare_runtime():
    """Run from the program folder so prefs/, fonts/ and dictionary/ stay writable."""
    if getattr(sys, 'frozen', False):
        base = os.path.dirname(os.path.abspath(sys.executable))
        internal = os.path.join(base, '_internal')
        if not os.path.isdir(os.path.join(base, 'prefs')) and os.path.isdir(os.path.join(internal, 'prefs')):
            base = internal
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    os.chdir(base)

    def _crash_log(exc_type, exc, tb):
        import traceback
        path = os.path.join(base, 'Sims4Translator.log')
        with open(path, 'a', encoding='utf-8') as handle:
            traceback.print_exception(exc_type, exc, tb, file=handle)
        sys.__excepthook__(exc_type, exc, tb)

    sys.excepthook = _crash_log
    return base


_APP_DIR = _prepare_runtime()

import glob
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QFontDatabase, QIcon

from windows.main_window import MainWindow

from singletons.state import app_state

from storages.packages import PackagesStorage
from storages.dictionaries import DictionariesStorage

from themes.stylesheet import stylesheet

import resource_rc


def main():
    sys.argv += ['-style', 'windows']

    app = QApplication(sys.argv)

    packages_storage = PackagesStorage()
    dictionaries_storage = DictionariesStorage()

    app_state.set_packages_storage(packages_storage)
    app_state.set_dictionaries_storage(dictionaries_storage)

    for path in glob.glob('fonts/*.ttf'):
        QFontDatabase.addApplicationFont(os.path.abspath(path))

    app.setStyleSheet(stylesheet())

    window = MainWindow()
    icon_file = os.path.join(_APP_DIR, 'resources', 'logo.ico')
    if os.path.isfile(icon_file):
        icon = QIcon(icon_file)
        app.setWindowIcon(icon)
        window.setWindowIcon(icon)
    window.show()

    exit_status = app.exec()

    app.setStyleSheet('')

    sys.exit(exit_status)


if __name__ == '__main__':
    main()
