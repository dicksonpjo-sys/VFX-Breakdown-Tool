# PyInstaller build recipe. Used by build_exe.bat. Produces a folder with VFXBreakdownTool.exe inside.
# -*- mode: python ; coding: utf-8 -*-
import os

block_cipher = None
binaries = []
for name in ("ffmpeg.exe", "ffprobe.exe"):
    p = os.path.join("bin", name)
    if os.path.exists(p):
        binaries.append((p, "bin"))

a = Analysis(
    ["VFXBreakdownTool.py"],
    pathex=[],
    binaries=binaries,
    datas=[("breakdown_tool/fonts", "breakdown_tool/fonts"), ("breakdown_tool/assets", "breakdown_tool/assets")],
    hiddenimports=["PySide6.QtSvg"],
    hookspath=[],
    runtime_hooks=[],
    excludes=["tkinter", "PySide6.QtWebEngineCore", "PySide6.QtWebEngineWidgets", "PySide6.Qt3DCore", "PySide6.QtQuick", "PySide6.QtQml"],
    cipher=block_cipher,
    noarchive=False,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)
exe = EXE(
    pyz, a.scripts, [],
    exclude_binaries=True,
    name="VFXBreakdownTool",
    debug=False,
    console=False,          # no black console window
    icon="breakdown_tool/assets/app_icon.ico",
)
coll = COLLECT(exe, a.binaries, a.zipfiles, a.datas, strip=False, upx=False, name="VFXBreakdownTool")
