#!/usr/bin/env python3
"""Write the theme's original, hand-authored SVG drawings.

Paths below are drawn directly in the 24-unit coordinate system. Helpers only
share SVG markup, the folded sheet, and the folder silhouette; no tracing,
external artwork, fonts converted to paths, or image generation is involved.
"""

from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
INK = "#3d4a57"
PAPER = "#f6f5f0"
SLATE = "#d9d6cb"
ORANGE = "#e0782f"
BLUE = "#3584e4"
GREEN = "#2ec27e"
RED = "#e01b24"
YELLOW = "#f6d32d"
PURPLE = "#9141ac"
TEAL = "#2190a4"
ICONS = {category: {} for category in ("actions", "places", "mimetypes", "status")}


def path(d, fill="none", **attrs):
    extra = "".join(f' {key.replace("_", "-")}="{value}"' for key, value in attrs.items())
    return f'<path d="{d}" fill="{fill}"{extra}/>'


def rect(x, y, w, h, fill="none", rx=1.5):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"/>'


def circle(x, y, r, fill="none"):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>'


def sheet():
    return path("M6 2.5h8l5 5V20a1.5 1.5 0 0 1-1.5 1.5h-11A1.5 1.5 0 0 1 5 20V4a1.5 1.5 0 0 1 1-1.5Z", PAPER) + path("M14 2.5V6a1.5 1.5 0 0 0 1.5 1.5H19", SLATE)


def folder(symbol="", opened=False):
    back = path("M2.5 7A1.5 1.5 0 0 1 4 5.5h5l2 2H20A1.5 1.5 0 0 1 21.5 9v10A1.5 1.5 0 0 1 20 20.5H4A1.5 1.5 0 0 1 2.5 19Z", PAPER)
    front = path("M2.5 10.5h19", SLATE)
    if opened:
        front = path("M2.5 20.5 5 11h17l-2.5 9.5Z", SLATE)
    return back + front + symbol


def badge(label, color):
    size = 5 if len(label) >= 4 else 6
    return sheet() + rect(3, 14, 18, 7.5, color, 1.5) + f'<text x="12" y="19.5" text-anchor="middle" font-family="sans-serif" font-weight="bold" font-size="{size}" fill="white" stroke="none">{escape(label)}</text>'


def add(category, name, drawing):
    if name in ICONS[category]:
        raise ValueError(f"Duplicate icon: {category}/{name}")
    ICONS[category][name] = drawing


def aliases(category, source, *names):
    for name in names:
        add(category, name, ICONS[category][source])


def action(name, drawing):
    add("actions", name, drawing)


def place(name, drawing):
    add("places", name, drawing)


def mime(name, drawing):
    add("mimetypes", name, drawing)


def status(name, drawing):
    add("status", name, drawing)


def drawings():
    # Actions: explicit paths, with the same two-unit optical margins.
    action("document-new", sheet() + path("M8 14h8m-4-4v8"))
    action("document-open", folder(path("M9 15h8m-3-3 3 3-3 3"), True))
    diskette = path("M4 3h13l4 4v14H3V4a1 1 0 0 1 1-1Z", PAPER) + rect(7, 3, 9, 6, BLUE, 0.5) + rect(7, 14, 10, 7, PAPER, 0.5)
    action("document-save", diskette)
    pencil = path("m14 19 5.5-5.5 2 2L16 21l-3 1Z", ORANGE)
    action("document-save-as", sheet() + path("M8 11h6m-6 4h3") + pencil)
    action("document-revert", sheet() + path("M8 12h5a3.5 3.5 0 0 1 0 7h-3M10.5 9.5 8 12l2.5 2.5"))
    action("document-print", rect(6, 2.5, 12, 6, PAPER, 0.5) + rect(2.5, 8, 19, 10, SLATE) + rect(6, 14, 12, 7.5, PAPER, 0.5) + path("M9 17h6m-6 2h6") + circle(18, 11, 0.9, GREEN))
    action("document-properties", sheet() + path("M8 11h8m-8 4h3m-3 4h3") + circle(15, 17, 3, BLUE) + path("M15 16v2"))
    action("window-close", path("m6 6 12 12M18 6 6 18"))
    action("application-exit", path("M10 3H4v18h6M9 12h12m-5-5 5 5-5 5"))
    action("edit-undo", path("M8 5 3 10l5 5M3 10h11a6 6 0 0 1 6 6v3"))
    action("edit-redo", path("m16 5 5 5-5 5m5-5H10a6 6 0 0 0-6 6v3"))
    action("edit-cut", circle(6, 17.5, 3, PAPER) + circle(18, 17.5, 3, PAPER) + path("M7.5 15 18 3M16.5 15 6 3"))
    action("edit-copy", rect(3, 3, 13, 15, SLATE) + rect(8, 7, 13, 15, PAPER))
    action("edit-paste", rect(4, 5, 16, 17, PAPER) + rect(8, 2, 8, 5, SLATE) + path("M8 12h8m-8 4h6"))
    trash = path("M6 7 7 21h10l1-14M4 7h16M9 7V3h6v4", PAPER)
    action("edit-delete", trash + path("M10 10v7m4-7v7"))
    action("edit-clear", path("m3 14 10-10 8 8-8 8H9Z", PAPER) + path("m3 14 5-5 8 8-3 3H9Z", ORANGE) + path("M13 21h8"))
    action("edit-select-all", rect(3, 3, 18, 18, "none", 1) + rect(7, 7, 10, 10, BLUE, 0.5))
    magnifier = circle(10, 10, 6.5, PAPER) + path("m15 15 6 6")
    action("edit-find", magnifier)
    action("edit-find-replace", circle(8.5, 8.5, 5, PAPER) + path("m12 12 4 4M3 19h17m-3-3 3 3-3 3"))
    for name, d in {
        "go-up": "M12 21V3M5 10l7-7 7 7",
        "go-down": "M12 3v18M5 14l7 7 7-7",
        "go-previous": "M21 12H3m7-7-7 7 7 7",
        "go-next": "M3 12h18m-7-7 7 7-7 7",
        "go-jump": "M4 20v-6a6 6 0 0 1 6-6h10m-5-5 5 5-5 5",
        "go-top": "M4 3h16M12 21V7m-6 6 6-6 6 6",
        "go-bottom": "M4 21h16M12 3v14m-6-6 6 6 6-6",
    }.items():
        action(name, path(d))
    home = path("m2.5 10 9.5-7.5 9.5 7.5M5 8.5V21h14V8.5", PAPER) + path("M9 21v-8h6v8", ORANGE)
    action("go-home", home)
    action("view-refresh", path("M20 9a8 8 0 0 0-14-3L3 9m0-5v5h5m-4 6a8 8 0 0 0 14 3l3-3m0 5v-5h-5"))
    action("view-list", rect(3, 4, 4, 4, SLATE, 0.5) + rect(3, 10, 4, 4, SLATE, 0.5) + rect(3, 16, 4, 4, SLATE, 0.5) + path("M11 6h10m-10 6h10m-10 6h10"))
    action("view-grid", rect(3, 3, 7, 7, SLATE, 1) + rect(14, 3, 7, 7, SLATE, 1) + rect(3, 14, 7, 7, SLATE, 1) + rect(14, 14, 7, 7, SLATE, 1))
    action("view-sort-ascending", path("M3 6h4m-4 6h7m-7 6h10M18 21V3m-3 3 3-3 3 3"))
    action("view-sort-descending", path("M3 6h10M3 12h7m-7 6h4M18 3v18m-3-3 3 3 3-3"))
    eye = path("M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12Z", PAPER) + circle(12, 12, 3, BLUE)
    action("view-reveal", eye)
    action("view-conceal", eye + path("M3 3 21 21"))
    action("view-preview", rect(2.5, 3.5, 19, 17, PAPER) + path("M14.5 3.5v17M6 8h5m-5 4h5m-5 4h3") + path("m16.5 11 3 2-3 2Z", BLUE))
    action("zoom-in", magnifier + path("M7 10h6m-3-3v6"))
    action("zoom-out", magnifier + path("M7 10h6"))
    action("zoom-original", magnifier + rect(7.5, 7.5, 5, 5, SLATE, 0.5))
    action("zoom-fit-best", path("M3 9V3h6m6 0h6v6m0 6v6h-6m-6 0H3v-6") + rect(8, 8, 8, 8, PAPER, 0.5))
    action("folder-new", folder(path("M8 15.5h8m-4-4v8")))
    action("list-add", path("M4 12h16M12 4v16"))
    action("list-remove", path("M4 12h16"))
    action("bookmark-new", path("M6 3h12v18l-6-4-6 4Z", YELLOW) + path("M9 10h6m-3-3v6"))
    pin = path("M19 9c0 5-7 12-7 12S5 14 5 9a7 7 0 0 1 14 0Z", ORANGE) + circle(12, 9, 2.5, PAPER)
    action("mark-location", pin)
    action("system-search", magnifier)
    action("object-select", path("m4 12 5 6L20 6"))
    action("media-playback-start", path("m7 3 14 9-14 9Z", GREEN))
    action("media-playback-pause", rect(5, 3, 5, 18, SLATE, 0.5) + rect(14, 3, 5, 18, SLATE, 0.5))
    action("media-playback-stop", rect(4, 4, 16, 16, RED, 1))
    action("format-text-wrap", path("M3 5h18M3 10h13a4 4 0 0 1 0 8h-5m3-3-3 3 3 3M3 15h3m-3 5h3"))
    action("insert-text", path("M3 5h10M3 10h10M3 15h6M3 20h6M18 4v16m-3-16h6m-6 16h6"))
    action("document-send", sheet() + path("M9 15h13m-4-4 4 4-4 4"))
    action("edit-move", rect(2.5, 5, 6, 14, SLATE, 0.5) + rect(15.5, 5, 6, 14, PAPER, 0.5) + path("M5 12h14m-4-4 4 4-4 4"))
    action("edit-rename", rect(2.5, 6, 19, 12, PAPER) + path("M5 12h7m5-9v18m-3-18h6m-6 18h6"))
    terminal = rect(2.5, 4, 19, 16, PAPER) + path("m6 8 4 4-4 4m7 0h5")
    action("utilities-terminal", terminal)
    action("preferences-system", path("M5 3v18M12 3v18M19 3v18") + rect(2.5, 6, 5, 4, SLATE, 1) + rect(9.5, 14, 5, 4, ORANGE, 1) + rect(16.5, 7, 5, 4, SLATE, 1))
    info = circle(12, 12, 9, BLUE) + path("M12 11v6") + circle(12, 7.5, 0.8, INK)
    action("help-about", info)
    action("help-contents", path("M3 4h5a5 5 0 0 1 4 2 5 5 0 0 1 4-2h5v16h-5a5 5 0 0 0-4 2 5 5 0 0 0-4-2H3Z", PAPER) + path("M12 6v16M6 8h3m6 0h3m-12 4h3m6 0h3"))
    link = path("m9 15 6-6m-5-3 2-2a5 5 0 0 1 7 7l-2 2M7 11l-2 2a5 5 0 0 0 7 7l2-2")
    action("emblem-symbolic-link-action", link)
    box = path("M3 9h18v12H3Z", PAPER) + path("m3 9 3-5h12l3 5Z", SLATE)
    action("archive-extract", box + path("M12 3v13m-4-4 4 4 4-4"))
    action("archive-create", box + path("M12 17V3M8 7l4-4 4 4"))
    panels = rect(2.5, 3.5, 19, 17, PAPER) + path("M12 3.5v17M3 7h18")
    action("view-dual", panels + path("M5 11h4m-4 4h4m6-4h4m-4 4h4"))
    action("object-flip-horizontal", path("M3 7h18m-4-4 4 4-4 4M21 17H3m4-4-4 4 4 4"))
    action("view-fullscreen", path("M3 9V3h6m6 0h6v6m0 6v6h-6m-6 0H3v-6"))
    action("view-restore", rect(7, 3, 14, 14, SLATE) + rect(3, 7, 14, 14, PAPER))
    action("tab-new", rect(2.5, 4, 19, 16, PAPER) + path("M3 8h18M8 14h8m-4-4v8"))
    action("window-new", rect(2.5, 3.5, 19, 17, PAPER) + path("M3 8h18M8 14h8m-4-4v8"))
    action("document-export", sheet() + path("M10 17 21 6m-6 0h6v6"))
    action("document-import", sheet() + path("M21 10 10 19m0-6v6h6"))
    action("format-justify-left", path("M3 4h18M3 9h12M3 14h18M3 19h12"))
    action("format-indent-more", path("M11 4h10M11 9h10m-10 5h10m-10 5h10M3 8l4 4-4 4"))
    action("format-indent-less", path("M11 4h10M11 9h10m-10 5h10m-10 5h10M7 8l-4 4 4 4"))
    aliases("actions", "view-list", "view-list-details", "view-list-bullet")
    aliases("actions", "view-grid", "view-list-icons", "view-app-grid")
    aliases("actions", "view-dual", "view-split-left-right")

    # Places share the exact same folder silhouette and symbol area.
    place("folder", folder())
    place("folder-open", folder(opened=True))
    place("user-home", home)
    place("user-desktop", rect(2.5, 3.5, 19, 13, PAPER) + path("M12 16.5V21m-5 0h10") + rect(5, 6, 6, 4, BLUE, 0.5))
    for name, symbol in {
        "folder-download": path("M12 12v6m-3-3 3 3 3-3"),
        "folder-documents": rect(9, 11.5, 6, 7.5, PAPER, 0.5) + path("M11 14h2m-2 2h2"),
        "folder-music": path("M11 17v-5l5-1v5") + circle(9.5, 17.5, 1.5, PURPLE) + circle(14.5, 16.5, 1.5, PURPLE),
        "folder-pictures": path("m7 18 3-4 3 3 2-2 3 3Z", GREEN) + circle(16, 12.5, 1, GREEN),
        "folder-videos": path("m10 12 6 3.5-6 3.5Z", RED),
        "folder-publicshare": circle(9, 13, 1.5, PAPER) + circle(15, 13, 1.5, PAPER) + path("M6 18a3 3 0 0 1 6 0 3 3 0 0 1 6 0"),
        "folder-templates": rect(8, 12, 8, 7, SLATE, 0.5) + path("M8 15h8m-5-3v7"),
        "folder-remote": circle(12, 15.5, 4, BLUE) + path("M8 15.5h8M12 11.5a8 8 0 0 0 0 8 8 8 0 0 0 0-8"),
        "folder-root": path("m14 12-4 7"),
        "folder-code": path("m9 12-3 3 3 3m6-6 3 3-3 3m-2-6-2 6"),
        "folder-games": path("M9 13h6l3 5-3 1-2-2h-2l-2 2-3-1Z", PURPLE) + path("M8 15h3m-1.5-1.5v3") + circle(15, 15.5, 0.7, PAPER),
        "folder-cloud": path("M8 18a2.5 2.5 0 0 1 0-5 4 4 0 0 1 7.5.5A2.3 2.3 0 0 1 17 18Z", BLUE),
        "folder-saved-search": circle(11, 14.5, 2.5, PAPER) + path("m13 16.5 3 3"),
        "folder-favorites": path("m12 11 1.7 2.7 3.3.8-2.2 2.2.3 3.3-3.1-1.4-3.1 1.4.3-3.3L7 14.5l3.3-.8Z", YELLOW),
    }.items():
        place(name, folder(symbol))
    server = rect(5, 2.5, 14, 19, SLATE) + path("M5 9h14M5 15h14M8 6h5m-5 6h5m-5 6h5") + circle(16, 6, 0.7, GREEN) + circle(16, 12, 0.7, GREEN) + circle(16, 18, 0.7, GREEN)
    place("network-server", server)
    place("network-workgroup", rect(8, 2.5, 8, 6, PAPER, 1) + rect(2.5, 15.5, 8, 6, PAPER, 1) + rect(13.5, 15.5, 8, 6, PAPER, 1) + path("M12 8.5V12m-5.5 3.5V12h11v3.5"))
    drive = rect(3, 4, 18, 16, SLATE) + path("M3 15h18") + circle(17.5, 17.5, 0.75, GREEN)
    place("drive-harddisk", drive)
    place("drive-removable-media", rect(7, 8, 10, 13, SLATE) + path("M9 8V2.5h6V8", PAPER) + path("M11 5v1m2-1v1M10 17h4"))
    optical = circle(12, 12, 9, PAPER) + circle(12, 12, 2.5, SLATE) + path("M7 6a8 8 0 0 0-3 5m13 7a8 8 0 0 0 3-5")
    place("media-optical", optical)
    place("user-trash", trash + path("M10 10v7m4-7v7"))
    place("user-trash-full", path("m7 8-1-5 5-1 2 5m0 0 2-5 4 2-2 5", SLATE) + path("M6 8 7 21h10l1-13M4 8h16", PAPER) + path("M10 11v6m4-6v6"))
    bookmark = path("M6 3h12v18l-6-4-6 4Z", YELLOW)
    star = path("m12 2.5 3 6 6.5 1-4.7 4.7 1.1 6.6-5.9-3.1-5.9 3.1 1.1-6.6L2.5 9.5l6.5-1Z", YELLOW)
    place("user-bookmarks", bookmark)
    place("starred", star)
    place("computer", rect(2.5, 3, 19, 13, PAPER) + path("M12 16v3m-5 0h10M3 22h18") + path("m7 10 3 3 7-7"))
    aliases("places", "folder-download", "folder-downloads")
    aliases("places", "folder-publicshare", "folder-public")
    aliases("places", "drive-harddisk", "drive-harddisk-system")
    aliases("places", "drive-removable-media", "drive-removable-media-usb")
    aliases("places", "media-optical", "drive-optical")
    aliases("places", "folder-remote", "network-network")

    # Status shapes distinguish meaning without relying on color alone.
    status("dialog-information", info)
    status("dialog-warning", path("M12 2.5 22 21H2Z", YELLOW) + path("M12 9v5") + circle(12, 17.5, 0.8, INK))
    status("dialog-error", circle(12, 12, 9, RED) + path("m8 8 8 8m0-8-8 8"))
    status("dialog-question", circle(12, 12, 9, BLUE) + path("M9 8a3 3 0 0 1 6 0c0 2-3 2-3 5") + circle(12, 17, 0.8, INK))
    status("emblem-ok", circle(12, 12, 9, GREEN) + path("m6.5 12 4 4 7-8"))
    lock = path("M7 10V7a5 5 0 0 1 10 0v3") + rect(4.5, 10, 15, 12, SLATE) + circle(12, 15, 1.5, INK) + path("M12 16v2")
    status("emblem-readonly", lock)
    status("emblem-symbolic-link", link)
    status("emblem-favorite", star)
    status("changes-prevent", lock)
    status("changes-allow", path("M9 10V7a5 5 0 0 1 10 0") + rect(4.5, 10, 15, 12, PAPER) + circle(12, 15, 1.5, INK) + path("M12 16v2"))
    status("process-working", path("M12 3v3m6.4-.4-2.1 2.1M21 12h-3m.4 6.4-2.1-2.1M12 21v-3m-6.4.4 2.1-2.1M3 12h3m-.4-6.4 2.1 2.1") + circle(12, 3, 1.3, ORANGE))
    status("emblem-important", path("M12 3 22 12 12 21 2 12Z", ORANGE) + path("M12 7v6") + circle(12, 16.5, 0.7, INK))
    status("image-missing", rect(3, 3, 18, 18, PAPER) + path("m6 17 4-5 3 3 3-4 3 6M3 3l18 18"))
    status("network-offline", circle(12, 12, 9, PAPER) + path("M3 12h18M12 3a16 16 0 0 0 0 18 16 16 0 0 0 0-18M3 3l18 18"))
    status("content-loading", circle(12, 12, 9, PAPER) + path("M12 6v6l4 3"))

    # All MIME icons begin with precisely the same folded paper sheet.
    lines = path("M8 11h8m-8 4h8m-8 4h4")
    mime("text-x-generic", sheet() + lines)
    aliases("mimetypes", "text-x-generic", "text-plain")
    for name, label, color in (
        ("text-x-script", "SCR", TEAL),
        ("text-x-csrc", "C", BLUE),
        ("text-x-chdr", "H", BLUE),
        ("text-x-c++src", "C++", BLUE),
        ("text-x-c++hdr", "H++", BLUE),
        ("text-x-python", "PY", BLUE),
        ("text-x-java", "JAVA", ORANGE),
        ("text-x-go", "GO", TEAL),
        ("text-rust", "RS", ORANGE),
        ("application-javascript", "JS", ORANGE),
        ("text-html", "HTML", ORANGE),
        ("text-css", "CSS", BLUE),
        ("application-json", "JSON", TEAL),
        ("application-xml", "XML", ORANGE),
        ("text-markdown", "MD", BLUE),
        ("text-x-log", "LOG", TEAL),
        ("text-x-makefile", "MAKE", GREEN),
        ("application-x-shellscript", "SH", GREEN),
        ("text-x-patch", "DIFF", GREEN),
        ("application-x-yaml", "YAML", PURPLE),
        ("application-toml", "TOML", ORANGE),
        ("text-csv", "CSV", GREEN),
        ("application-sql", "SQL", TEAL),
        ("application-pdf", "PDF", RED),
        ("application-msword", "DOC", BLUE),
        ("application-vnd.oasis.opendocument.text", "ODT", BLUE),
        ("application-vnd.oasis.opendocument.spreadsheet", "ODS", GREEN),
        ("application-vnd.oasis.opendocument.presentation", "ODP", ORANGE),
        ("application-epub+zip", "EPUB", PURPLE),
        ("image-png", "PNG", GREEN),
        ("image-jpeg", "JPG", GREEN),
        ("image-gif", "GIF", GREEN),
        ("image-svg+xml", "SVG", ORANGE),
        ("image-webp", "WEBP", GREEN),
        ("audio-mpeg", "MP3", PURPLE),
        ("audio-x-flac", "FLAC", PURPLE),
        ("audio-x-wav", "WAV", PURPLE),
        ("video-mp4", "MP4", RED),
        ("video-x-matroska", "MKV", RED),
        ("application-zip", "ZIP", ORANGE),
        ("application-x-tar", "TAR", ORANGE),
        ("application-x-compressed-tar", "TGZ", ORANGE),
        ("application-x-7z-compressed", "7Z", ORANGE),
        ("application-x-rar", "RAR", ORANGE),
        ("application-x-xz", "XZ", ORANGE),
        ("application-x-bzip", "BZ2", ORANGE),
        ("application-vnd.debian.binary-package", "DEB", RED),
        ("application-x-rpm", "RPM", RED),
        ("application-x-sharedlib", "LIB", TEAL),
        ("application-x-object", "OBJ", TEAL),
        ("font-x-generic", "FONT", PURPLE),
        ("application-x-font-ttf", "TTF", PURPLE),
        ("application-x-font-otf", "OTF", PURPLE),
        ("application-x-sqlite3", "DB", TEAL),
        ("application-x-virtualbox-vdi", "VDI", BLUE),
        ("application-x-qemu-disk", "QCOW", BLUE),
        ("application-x-raw-disk-image", "RAW", BLUE),
        ("application-x-cd-image", "ISO", BLUE),
        ("text-x-typescript", "TS", BLUE),
        ("application-x-php", "PHP", PURPLE),
        ("text-x-ruby", "RB", RED),
        ("text-x-lua", "LUA", BLUE),
        ("text-x-kotlin", "KT", PURPLE),
        ("text-x-swift", "SWFT", ORANGE),
        ("text-x-dockerfile", "DOCK", BLUE),
        ("application-gzip", "GZ", ORANGE),
        ("application-zstd", "ZST", ORANGE),
        ("application-x-bzip-compressed-tar", "TBZ", ORANGE),
        ("application-x-xz-compressed-tar", "TXZ", ORANGE),
        ("application-vnd.openxmlformats-officedocument.wordprocessingml.document", "DOCX", BLUE),
        ("application-vnd.openxmlformats-officedocument.spreadsheetml.sheet", "XLSX", GREEN),
        ("application-vnd.openxmlformats-officedocument.presentationml.presentation", "PPTX", ORANGE),
    ):
        mime(name, badge(label, color))
    mime("x-office-document", sheet() + path("M8 11h8m-8 4h8m-8 4h4") + rect(15, 17, 2, 3, BLUE, 0.5))
    mime("x-office-spreadsheet", sheet() + rect(7.5, 11, 9, 8, PAPER, 0.5) + path("M7.5 11h9v3h-9Z", GREEN) + path("M7.5 16.5h9M12 11v8"))
    mime("x-office-presentation", sheet() + rect(7.5, 11, 9, 6.5, PAPER, 0.5) + path("M12 17.5V20m-3 0h6") + path("m11 12.5 3 1.75L11 16Z", ORANGE))
    mime("image-x-generic", sheet() + path("m7 19 4-6 3 4 2-2 2 4Z", GREEN) + circle(15.5, 11, 1.5, SLATE))
    mime("audio-x-generic", sheet() + path("M10 18v-7l6-1v7") + circle(8.5, 18, 1.5, PURPLE) + circle(14.5, 17, 1.5, PURPLE))
    mime("video-x-generic", sheet() + rect(7.5, 11, 9, 8, PAPER, 0.5) + path("m10.5 12.5 4 2.5-4 2.5Z", RED))
    mime("package-x-generic", sheet() + path("m7 13 5-2 5 2v6H7Z", ORANGE) + path("m7 13 5 2 5-2m-5 2v4"))
    mime("application-x-executable", sheet() + rect(7.5, 11, 9, 8, SLATE, 0.5) + path("m10 13 4 2-4 2Z", GREEN))
    mime("application-pgp-keys", sheet() + circle(10, 12.5, 2.5, YELLOW) + path("M12 14.5 17 19m-2-2 1.5-1.5"))
    mime("application-x-x509-ca-cert", sheet() + path("M8 11h8v4c0 3-4 5-4 5s-4-2-4-5Z", GREEN) + path("m10 14 1.5 2 2.5-3"))
    mime("application-x-desktop", sheet() + rect(7.5, 11, 9, 6, BLUE, 0.5) + path("M12 17v3m-3 0h6"))
    mime("text-calendar", sheet() + rect(7.5, 11, 9, 8, PAPER, 0.5) + path("M7.5 11h9v3h-9Z", RED) + path("M10 10v2m4-2v2m-4 4h1m2 0h1"))
    mime("text-vcard", sheet() + circle(12, 12.5, 2, BLUE) + path("M8 19v-1a4 4 0 0 1 8 0v1Z", SLATE))
    mime("inode-symlink", sheet() + path("M8 19v-3a3 3 0 0 1 3-3h6m-3-3 3 3-3 3"))
    mime("application-octet-stream", sheet() + path("M9.5 12a2.5 2.5 0 0 1 5 0c0 2-2.5 2-2.5 4") + circle(12, 19, 0.7, INK))
    for source, names in {
        "text-rust": ("text-x-rust",),
        "text-x-go": ("text-x-go-src",),
        "application-javascript": ("text-javascript", "application-x-javascript"),
        "text-markdown": ("text-x-markdown",),
        "application-x-yaml": ("application-yaml", "text-yaml", "text-x-yaml"),
        "application-toml": ("text-x-toml",),
        "text-x-patch": ("text-x-diff",),
        "application-xml": ("text-xml",),
        "application-x-shellscript": ("text-x-sh",),
        "application-x-bzip": ("application-x-bzip2",),
        "application-x-rar": ("application-vnd.rar", "application-x-rar-compressed"),
        "application-x-sqlite3": ("application-vnd.sqlite3", "application-x-sqlite2"),
        "audio-mpeg": ("audio-mp3",),
        "audio-x-flac": ("audio-flac",),
        "audio-x-wav": ("audio-wav", "audio-vnd.wave"),
        "font-x-generic": ("x-office-font",),
        "application-x-font-ttf": ("font-ttf",),
        "application-x-font-otf": ("font-otf",),
        "application-x-executable": ("application-x-pie-executable",),
    }.items():
        aliases("mimetypes", source, *names)


def main():
    drawings()
    for category, icons in ICONS.items():
        directory = ROOT / "scalable" / category
        directory.mkdir(parents=True, exist_ok=True)
        for name, drawing in sorted(icons.items()):
            svg = (
                '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" '
                'viewBox="0 0 24 24" fill="none" stroke="#3d4a57" stroke-width="1.75" '
                'stroke-linecap="round" stroke-linejoin="round">\n'
                + "\n".join("  " + part for part in drawing.replace("><", ">\n<").splitlines())
                + "\n</svg>\n"
            )
            (directory / f"{name}.svg").write_text(svg, encoding="utf-8")
        print(f"scalable/{category}: {len(icons)} icons")


if __name__ == "__main__":
    main()
