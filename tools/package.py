"""Đóng gói skill thành dist/software-design.zip để tải lên claude.ai.

Chạy:  python tools/package.py
Zip có thư mục gốc software-design/ chứa đúng các file skill dùng lúc chạy:
SKILL.md, references/, assets/, scripts/. Bỏ qua tests/, tools/, README.md, cache.
"""
from __future__ import annotations

import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = "software-design"
INCLUDE = ["SKILL.md", "references", "assets", "scripts"]
OUT = ROOT / "dist" / f"{NAME}.zip"


def files() -> list[Path]:
    result = []
    for entry in INCLUDE:
        path = ROOT / entry
        if path.is_file():
            result.append(path)
        else:
            result.extend(p for p in sorted(path.rglob("*"))
                          if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc")
    return result


def main() -> None:
    OUT.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in files():
            zf.write(path, f"{NAME}/{path.relative_to(ROOT).as_posix()}")
    with zipfile.ZipFile(OUT) as zf:
        names = zf.namelist()
    print(f"{OUT} ({OUT.stat().st_size} bytes, {len(names)} files)")
    for n in names:
        print("  " + n)


if __name__ == "__main__":
    main()
