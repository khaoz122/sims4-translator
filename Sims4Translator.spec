# -*- mode: python ; coding: utf-8 -*-
"""Folder build. Windows: pyinstaller --noconfirm Sims4Translator.spec
Mac: the same command, on a Mac, produces Sims4Translator.app."""

import sys

from PyInstaller.utils.hooks import collect_all

pyside_datas, pyside_binaries, pyside_hidden = collect_all('PySide6')
is_darwin = sys.platform == 'darwin'

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=pyside_binaries,
    datas=[
        ('prefs', 'prefs'),
        ('fonts', 'fonts'),
        ('resources/logo.ico', 'resources'),
        ('resources/images/logo.png', 'resources'),
    ] + pyside_datas,
    hiddenimports=pyside_hidden,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='Sims4Translator',
    icon=None if is_darwin else 'resources/logo.ico',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    contents_directory='.',
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name='Sims4Translator',
    contents_directory='.',
)

if is_darwin:
    app = BUNDLE(
        coll,
        name='Sims4Translator.app',
        icon='resources/logo.icns',
        bundle_identifier='com.khaoz122.sims4translator',
        codesign_identity='-',
    )
