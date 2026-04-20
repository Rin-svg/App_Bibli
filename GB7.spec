# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_all

datas = [('ai_manager.py', '.'), ('database.py', '.'), ('Inscription.py', '.'), ('licence.py', '.'), ('login.py', '.'), ('statistiques.py', '.'), ('stock.py', '.'), ('transactions.py', '.'), ('utils.py', '.'), ('validations.py', '.'), ('Farmhouse.otf', '.'), ('logo.ico', '.')]
binaries = []
hiddenimports = ['google.genai']
tmp_ret = collect_all('pyzbar')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('customtkinter')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('google')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]


a = Analysis(
    ['main.py'],
    pathex=['C:\\Users\\RN-Re\\Documents\\PROJET PYTHON\\App_bibli\\.venv\\Lib\\site-packages\\customtkinter', 'C:\\Users\\RN-Re\\Documents\\PROJET PYTHON\\App_bibli\\.venv\\Lib\\site-packages'],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='GB7',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['logo.ico'],
)
