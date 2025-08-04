from PyInstaller.building.build_main import Analysis, PYZ, EXE

a = Analysis(
    ['PrintTrue.py'],
    pathex=[],
    binaries=[],
    datas=[('KSM1.ico', '.')],
    hiddenimports=['PIL', 'PIL._imagingtk', 'PIL._tkinter_finder', 'tkinter'],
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
    a.binaries,
    a.datas,
    name='Ajustador de Imagenes',
    debug=False,
    strip=False,
    upx=True,
    console=False,
    icon='KSM1.ico',
)
