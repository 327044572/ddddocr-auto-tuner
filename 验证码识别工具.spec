# -*- mode: python ; coding: utf-8 -*-

import os

dist_path = r'C:\Users\c1732\Desktop\暴力测试\dist'

a = Analysis(
    ['main.py'],
    pathex=['C:\\Users\\c1732\\Desktop\\暴力测试'],
    binaries=[],
    datas=[
        ('brute_tester.py', '.'), 
        ('config_manager.py', '.'), 
        ('batch_recognizer.py', '.'), 
        ('image_processor.py', '.'),
        ('C:\\Users\\c1732\\AppData\\Roaming\\Python\\Python38\\site-packages\\ddddocr\\common.onnx', 'ddddocr'),
        ('C:\\Users\\c1732\\AppData\\Roaming\\Python\\Python38\\site-packages\\ddddocr\\common_det.onnx', 'ddddocr'),
        ('C:\\Users\\c1732\\AppData\\Roaming\\Python\\Python38\\site-packages\\ddddocr\\common_old.onnx', 'ddddocr'),
    ],
    hiddenimports=['brute_tester', 'config_manager', 'batch_recognizer', 'image_processor', 'ddddocr', 'cv2', 'PIL', 'numpy'],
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
    name='验证码识别工具',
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
)
