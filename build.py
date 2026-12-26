# SPDX-License-Identifier: GPL-3.0-or-later
"""Build a legacy Blender add-on ZIP using only the Python standard library."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


def build():
    root = Path(__file__).resolve().parent
    target = root / "dist" / "ntab_shelf-1.0.0-GPL.zip"
    target.parent.mkdir(exist_ok=True)
    files = {
        "__init__.py": root / "ntab_shelf" / "__init__.py",
        "panels.py": root / "ntab_shelf" / "panels.py",
        "LICENSE": root / "LICENSE",
        "README.md": root / "docs" / "usage.md",
    }
    with ZipFile(target, "w", compression=ZIP_DEFLATED) as package:
        for name, source in files.items():
            package.write(source, "ntab_shelf/" + name)
    print(target)


if __name__ == "__main__":
    build()
