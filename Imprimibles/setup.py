from cx_Freeze import setup, Executable
import sys

base = "Win32GUI" if sys.platform == "win32" else None

setup(
    name="Ajustador de Imagenes",
    version="1.0",
    description="Ajustador de Imágenes para Impresión",
    executables=[
        Executable(
            "PrintTrue.py",
            base=base,
            icon="KSM1.ico",
            target_name="Ajustador de Imagenes.exe"
        )
    ],
    options={
        "build_exe": {
            "includes": ["tkinter", "PIL"],
            "include_files": ["KSM1.ico"],
            "packages": ["PIL", "tkinter"],
            "excludes": ["test"]
        }
    }
)
