#!/usr/bin/env python3
"""Write a self-contained, offline contact sheet using only the standard library."""

import base64
from collections import defaultdict
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    groups = defaultdict(list)
    for filename in sorted((ROOT / "scalable").rglob("*.svg")):
        groups[filename.parent.relative_to(ROOT).as_posix()].append(filename)
    total = sum(len(files) for files in groups.values())
    parts = ['''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Manzolo icon contact sheet</title>
<style>
* { box-sizing: border-box; }
body { margin: 0; padding: 24px; color: #26323d; background: #e8e7e2;
       font: 14px/1.5 system-ui, sans-serif; }
h1 { margin: 0; } h2 { margin-top: 40px; }
nav { display: flex; flex-wrap: wrap; gap: 16px; }
a { color: #204e8b; } header { max-width: 900px; }
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(265px, 1fr)); gap: 14px; }
.card { min-width: 0; overflow: hidden; border: 1px solid #b7bab9; border-radius: 8px; background: white; }
h3 { font-size: 12px; font-weight: 600; overflow-wrap: anywhere; margin: 0; padding: 12px; }
.sample { display: flex; align-items: flex-end; justify-content: space-around; padding: 12px 8px; gap: 10px; }
.light { background: #f6f5f0; color: #3d4a57; }
.dark { background: #24292f; color: #e6e9ed; }
.size { display: flex; align-items: center; flex-direction: column; gap: 6px; }
.size span { font-size: 11px; } img { display: block; }
@media print { body { padding: 0; } .card { break-inside: avoid; } .sample { print-color-adjust: exact; } }
</style></head><body><header><h1>Manzolo</h1>''']
    parts.append(f'<p>{total} hand-drawn SVG icons. Every icon appears at 16, 24 and 48 px on both light and dark backgrounds.</p>')
    parts.append('<p>These are fixed dark-slate outlines. The dark swatches expose contrast limits; this theme does not recolor symbolic icons.</p><nav aria-label="Icon categories">')
    for group in sorted(groups):
        parts.append(f'<a href="#{escape(group)}">{escape(group)} ({len(groups[group])})</a>')
    parts.append('</nav></header><main>')
    for group, files in sorted(groups.items()):
        parts.append(f'<section id="{escape(group)}"><h2>{escape(group)} · {len(files)}</h2><div class="grid">')
        for filename in files:
            encoded = base64.b64encode(filename.read_bytes()).decode("ascii")
            uri = "data:image/svg+xml;base64," + encoded
            parts.append(f'<article class="card"><h3>{escape(filename.stem)}</h3>')
            for background in ("light", "dark"):
                parts.append(f'<div class="sample {background}" aria-label="{background} background">')
                for size in (16, 24, 48):
                    parts.append(f'<div class="size"><img src="{uri}" width="{size}" height="{size}" alt="{escape(filename.stem)}"><span>{size} px</span></div>')
                parts.append('</div>')
            parts.append('</article>')
        parts.append('</div></section>')
    parts.append('</main></body></html>')
    destination = ROOT / "sheet.html"
    destination.write_text("\n".join(parts) + "\n", encoding="utf-8")
    print(f"Wrote {destination.name}: {total} icons, 6 samples each")


if __name__ == "__main__":
    main()
