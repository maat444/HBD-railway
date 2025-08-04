### Solución 3: Crear un archivo spec
Si las soluciones anteriores no funcionan, crea un archivo `PrintTrue.spec` en la misma carpeta:

# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['PrintTrue.py'],
    pathex=['C:/Users/Usuario/Desktop/QR_code/Imprimibles'],
    binaries=[],
    datas=[('KSM1.ico', '.')],
    hiddenimports=['PIL', 'PIL._imagingtk', 'PIL._tkinter_finder'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='Ajustador de Imagenes',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='KSM1.ico'
)
