#!/usr/bin/env python3
"""Build a standalone Windows .exe for the ChatBot server (bundles the frontend)."""
from __future__ import annotations

import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
NAME = "ChatBot"

# Exclude heavy packages that are installed in the build environment but not
# used by this app, otherwise PyInstaller scans/bundles them and the exe grows
# to hundreds of MB (or the build stalls).
EXCLUDES = [
    "pandas", "numpy", "scipy", "matplotlib", "sklearn", "scikit-learn",
    "sqlalchemy", "pydub", "PIL", "PyQt5", "PyQt6", "PySide2", "PySide6",
    "gi", "wx", "IPython", "jupyter", "notebook", "tkinter", "test",
    "unittest", "pytest", "torch", "tensorflow", "cv2", "django",
]


def main() -> int:
    sep = ";" if sys.platform == "win32" else ":"
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile", "--noconfirm", "--clean",
        "--name", NAME,
        "--distpath", os.path.join(ROOT, "dist"),
        "--workpath", os.path.join(ROOT, "build"),
        "--specpath", os.path.join(ROOT, "build"),
        "--paths", ROOT,
        "--add-data", f"{os.path.join(ROOT, 'index.html')}{sep}.",
        "--add-data", f"{os.path.join(ROOT, 'style.css')}{sep}.",
        "--add-data", f"{os.path.join(ROOT, 'script.js')}{sep}.",
        "--hidden-import", "flask_cors",
    ]
    for mod in EXCLUDES:
        cmd.extend(["--exclude-module", mod])
    cmd.append(os.path.join(ROOT, "app.py"))
    print("Running:", " ".join(cmd))
    proc = subprocess.run(cmd, cwd=ROOT)
    if proc.returncode != 0:
        print("Build FAILED")
        return proc.returncode
    exe = os.path.join(ROOT, "dist", NAME + ".exe")
    if os.path.exists(exe):
        print("SUCCESS:", exe, f"({os.path.getsize(exe) / (1024 * 1024):.1f} MB)")
        print("Run it, then open http://127.0.0.1:5000 in a browser.")
    else:
        print("Build finished but exe not found at", exe)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
