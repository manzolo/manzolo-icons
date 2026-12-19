#!/usr/bin/env python3
"""Validate Manzolo SVGs and freedesktop theme metadata (standard library only)."""

import argparse
from collections import Counter
import configparser
from pathlib import Path, PurePosixPath
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
NS = "http://www.w3.org/2000/svg"
ACCENTS = {"#e0782f", "#3584e4", "#2ec27e", "#e01b24", "#f6d32d", "#9141ac", "#2190a4"}
COLORS = ACCENTS | {"#3d4a57", "#f6f5f0", "#d9d6cb", "white", "#fff", "#ffffff", "none"}
COLOR_ATTRIBUTES = {"fill", "stroke", "color", "stop-color", "flood-color", "lighting-color"}
ELEMENTS = {"svg", "g", "path", "rect", "circle", "ellipse", "line", "polyline", "polygon", "text", "title", "desc"}
CONTEXTS = {"actions": "Actions", "places": "Places", "mimetypes": "MimeTypes", "status": "Status"}


def local_name(name):
    return name.rsplit("}", 1)[-1]


def check_svg(filename):
    """Return all errors for one file; never silently skip malformed XML."""
    try:
        source = filename.read_text(encoding="utf-8")
        root = ET.fromstring(source)
    except (OSError, UnicodeError, ET.ParseError) as error:
        return [f"cannot parse SVG: {error}"]
    errors = []
    if "<!DOCTYPE" in source.upper() or "<!ENTITY" in source.upper():
        errors.append("DOCTYPE and entity declarations are forbidden")
    if root.tag != f"{{{NS}}}svg":
        errors.append("root must be an SVG element in the SVG namespace")
    if root.get("viewBox") != "0 0 24 24":
        errors.append('viewBox must be exactly "0 0 24 24"')
    for attribute in ("width", "height"):
        if root.get(attribute) != "24":
            errors.append(f'{attribute} must be "24"')
    if "transform" in root.attrib:
        errors.append("root transforms are forbidden")
    required = {"fill": "none", "stroke": "#3d4a57", "stroke-width": "1.75", "stroke-linecap": "round", "stroke-linejoin": "round"}
    for attribute, value in required.items():
        if root.get(attribute) != value:
            errors.append(f'root {attribute} must be "{value}"')
    accents = set()
    for element in root.iter():
        tag = local_name(element.tag)
        if element.tag != f"{{{NS}}}{tag}" or tag not in ELEMENTS:
            errors.append(f"forbidden element <{tag}>")
        for key, value in element.attrib.items():
            attribute = local_name(key)
            normalized = value.strip().lower()
            if attribute in COLOR_ATTRIBUTES:
                if normalized not in COLORS:
                    errors.append(f"{attribute}: color outside palette: {value}")
                if normalized in ACCENTS:
                    accents.add(normalized)
            if attribute == "style":
                errors.append("style attributes are forbidden; use SVG presentation attributes")
            if attribute.lower().startswith("on"):
                errors.append(f"event handler {attribute} is forbidden")
            if attribute in {"href", "src"} and not value.strip().startswith("#"):
                errors.append(f"external or embedded reference is forbidden: {attribute}={value}")
            if attribute == "base":
                errors.append("base URI overrides are forbidden")
            if re.search(r"url\s*\(", value, re.IGNORECASE):
                errors.append(f"URL paint/resource references are forbidden: {attribute}")
            if attribute == "stroke" and normalized not in {"#3d4a57", "none"}:
                errors.append("outlines must use dark slate #3d4a57")
            if attribute == "stroke-width" and value != "1.75":
                errors.append("stroke-width must be 1.75")
            if attribute in {"stroke-linecap", "stroke-linejoin"} and value != "round":
                errors.append(f"{attribute} must be round")
            if attribute in {"opacity", "fill-opacity", "stroke-opacity"} and value != "1":
                errors.append("translucent colors are outside the palette")
        if tag == "text":
            if filename.parent.name != "mimetypes":
                errors.append("text glyphs are reserved for MIME file-type badges")
            for attribute, value in {"font-family": "sans-serif", "font-weight": "bold", "stroke": "none"}.items():
                if element.get(attribute) != value:
                    errors.append(f"badge text {attribute} must be {value}")
            if element.get("fill", "").lower() not in {"white", "#fff", "#ffffff"}:
                errors.append("badge text must be white")
            try:
                if not 5 <= float(element.get("font-size", "nan")) <= 7:
                    raise ValueError
            except ValueError:
                errors.append("badge text font-size must be between 5 and 7")
            badge_rects = [node for node in root.iter(f"{{{NS}}}rect") if node.get("fill", "").lower() in ACCENTS]
            if not badge_rects:
                errors.append("badge text requires a colored rectangle")
    if len(accents) > 1:
        errors.append("more than one accent color: " + ", ".join(sorted(accents)))
    return errors


def check_index(root, directories):
    filename = root / "index.theme"
    parser = configparser.ConfigParser(interpolation=None)
    parser.optionxform = str
    try:
        with filename.open(encoding="utf-8") as handle:
            parser.read_file(handle)
    except (OSError, UnicodeError, configparser.Error) as error:
        return [f"cannot parse index.theme: {error}"]
    if "Icon Theme" not in parser:
        return ["missing [Icon Theme] section"]
    errors = []
    theme = parser["Icon Theme"]
    for key, expected in {"Name": "Manzolo", "Inherits": "Adwaita,hicolor"}.items():
        if theme.get(key) != expected:
            errors.append(f"{key} must be {expected}")
    if not theme.get("Comment", "").strip():
        errors.append("missing Comment")
    listed = [item.strip() for item in theme.get("Directories", "").split(",") if item.strip()]
    if not listed:
        errors.append("Directories must list icon directories")
    if len(listed) != len(set(listed)):
        errors.append("Directories contains duplicates")
    for directory in sorted(set(directories) - set(listed)):
        errors.append(f"directory with icons is not listed: {directory}")
    for directory in listed:
        parts = PurePosixPath(directory)
        if parts.is_absolute() or ".." in parts.parts or "\\" in directory:
            errors.append(f"invalid directory path: {directory}")
            continue
        if not (root / directory).is_dir():
            errors.append(f"listed directory does not exist: {directory}")
        if directory not in parser:
            errors.append(f"missing [{directory}] section")
            continue
        section = parser[directory]
        for key, value in {"Size": "24", "MinSize": "8", "MaxSize": "512", "Type": "Scalable"}.items():
            if section.get(key) != value:
                errors.append(f"[{directory}] {key} must be {value}")
        expected = CONTEXTS.get(parts.name)
        if not expected or section.get("Context") != expected:
            errors.append(f"[{directory}] Context must match its icon category")
    return errors


def check_theme(root):
    counts = Counter()
    errors = []
    for filename in sorted(root.rglob("*.svg")):
        relative = filename.relative_to(root)
        counts[relative.parent.as_posix()] += 1
        errors.extend(f"{relative}: {error}" for error in check_svg(filename))
    if not counts:
        errors.append("theme: no SVG icons found")
    errors.extend(f"index.theme: {error}" for error in check_index(root, counts))
    return counts, errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path, default=ROOT, help="theme directory (default: repository)")
    args = parser.parse_args(argv)
    counts, errors = check_theme(args.root.resolve())
    for directory, count in sorted(counts.items()):
        print(f"{directory}: {count} icons")
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    print(f"OK: {sum(counts.values())} SVG icons and index.theme")
    return 0


if __name__ == "__main__":
    sys.exit(main())
