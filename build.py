# SPDX-License-Identifier: GPL-3.0-or-later
"""Build a legacy Blender add-on ZIP using only the Python standard library."""
import ast
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


def build():
    root = Path(__file__).resolve().parent
    source = root / "ntab_shelf"
    module = ast.parse((source / "__init__.py").read_text(encoding="utf-8"))
    info = next(ast.literal_eval(node.value) for node in module.body
                if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)
                and node.targets[0].id == "bl_info")
    version = ".".join(map(str, info["version"]))
    target = root / "dist" / f"ntab_shelf-{version}-GPL.zip"
    target.parent.mkdir(exist_ok=True)
    files = {
        "__init__.py": source / "__init__.py",
        "panels.py": source / "panels.py",
        "manager.py": source / "manager.py",
        "i18n.py": source / "i18n.py",
        "LICENSE": root / "LICENSE",
        "README.md": root / "docs" / "usage.md",
    }
    with ZipFile(target, "w") as package:
        for name, path in files.items():
            # Use fixed metadata so checkout timestamps do not affect the ZIP.
            entry = ZipInfo("ntab_shelf/" + name)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            package.writestr(entry, path.read_bytes(), compress_type=ZIP_DEFLATED)
    print(target)


if __name__ == "__main__":
    build()
