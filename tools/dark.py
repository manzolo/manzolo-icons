#!/usr/bin/env python3
"""Build Manzolo-Dark from Manzolo: the same icons for dark backgrounds.

The neutral colours swap places, outlines become light and paper becomes
dark; the accents stay. Usage: dark.py SOURCE_THEME_DIR TARGET_DIR
"""
import pathlib
import re
import shutil
import sys

SWAP = {
    "#3d4a57": "#e8e6e0",   # outline: dark slate -> light
    "#f6f5f0": "#3d4a57",   # paper -> dark slate
    "#d9d6cb": "#5e6b78",   # light slate -> mid slate
}
PATTERN = re.compile("|".join(re.escape(c) for c in SWAP), re.IGNORECASE)


def darken(svg: str) -> str:
    return PATTERN.sub(lambda m: SWAP[m.group(0).lower()], svg)


def main(source: str, target: str) -> int:
    src, dst = pathlib.Path(source), pathlib.Path(target)
    if dst.exists():
        shutil.rmtree(dst)
    for path in sorted(src.glob("scalable/*/*.svg")):
        out = dst / path.relative_to(src)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(darken(path.read_text(encoding="utf-8")), encoding="utf-8")
    theme = (src / "index.theme").read_text(encoding="utf-8")
    theme = theme.replace("Name=Manzolo", "Name=Manzolo-Dark", 1)
    theme = theme.replace("Inherits=Adwaita", "Inherits=Manzolo,Adwaita", 1)
    (dst / "index.theme").write_text(theme, encoding="utf-8")
    shutil.copy(src / "LICENSE", dst / "LICENSE")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2]))
