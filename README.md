# Manzolo Icons

Manzolo is a reusable freedesktop icon theme for small GTK desktop programs,
including text editors and two-panel file managers. It includes actions, places,
file types, and status indicators, with original hand-written SVG drawings.
Standard freedesktop and commonly used GTK/Adwaita icon names let applications
use the theme through ordinary icon-name lookups. Application-specific names,
such as `view-dual` and `folder-code`, extend those families. Missing icons fall
back to Adwaita, then hicolor.

All icons are independent SVG files in `scalable/{actions,places,mimetypes,status}`.
There are no runtime dependencies on the drawing tools, external assets, or the
network. The theme metadata supports sizes from 8 to 512 pixels, with a nominal
size of 24. Installations need an SVG loader, as standard GTK desktops provide.

## Style

- Every SVG has `width="24" height="24" viewBox="0 0 24 24"`, without a root transform.
- Outlines use dark slate `#3d4a57`, width `1.75`, rounded caps and rounded joins.
- Neutral fills are paper `#f6f5f0` and light slate `#d9d6cb`. Use `none` for open areas.
- Each icon may use at most one accent: orange `#e0782f`, blue `#3584e4`,
  green `#2ec27e`, red `#e01b24`, yellow `#f6d32d`, purple `#9141ac`, or teal `#2190a4`.
- Use few shapes and check the result at 16 pixels. File types share one paper
  sheet with a folded top-right corner; folder variants share one folder outline.
- Text is reserved for file-type badges: white, bold `sans-serif`, font size 5–7,
  on an accent-colored rounded rectangle at the bottom of the sheet. Other
  symbols, including the root-folder slash and information mark, are paths.
- No gradients, filters, images, scripts, stylesheets, inline CSS, external
  references, or translucent colors belong in the SVGs.

These are fixed-color icons, not GTK recolorable `-symbolic` assets. Their
dark-slate outlines have limited contrast on very dark surfaces; the contact
sheet deliberately shows that limitation as well as their light-surface appearance.
Applications should request the regular icon names to use these drawings.


## The dark variant

`make install` also builds **Manzolo-Dark** (`tools/dark.py`): the same icons
with the neutral colours swapped, light outlines and dark paper, for dark
backgrounds. It is generated, never edited by hand. A program picks it when
its interface is dark:

```c
g_object_set (gtk_settings_get_default (), "gtk-icon-theme-name",
              dark ? "Manzolo-Dark" : "Manzolo", NULL);
```

## Install and remove

Install for the current user at `~/.local/share/icons/Manzolo`:

```sh
make install
```

Install system-wide at `/usr/share/icons/Manzolo`:

```sh
sudo make install PREFIX=/usr
```

`PREFIX` defaults to `~/.local`. `DESTDIR` is also supported for packaging, for
example `make install PREFIX=/usr DESTDIR="$PWD/staging"`. The install target
checks the theme, copies its SVGs, metadata and MIT license, and refreshes the
icon cache if `gtk-update-icon-cache` is available. Python 3 is required to run
the checks and development tools; they use only the standard library.

Remove the corresponding installation with `make uninstall`, or
`sudo make uninstall PREFIX=/usr`. This removes the entire installed Manzolo
directory, including any icons added directly to that installation.

## Use in a GTK3 program

After `gtk_init()`, set the application process's GTK settings:

```c
g_object_set (gtk_settings_get_default (), "gtk-icon-theme-name",
              "Manzolo", NULL);

GtkWidget *save_image = gtk_image_new_from_icon_name ("document-save",
                                                    GTK_ICON_SIZE_BUTTON);
```

This changes the theme used by this application's GTK settings; it does not
change the user's saved desktop theme. Install the theme in an icon search path
first. Programs that use multiple GDK screens should set their screen-specific
`GtkSettings` as appropriate.

For files, use GIO's content-type icon lookup (`g_content_type_get_icon`) or the
file's `standard::icon` attribute. MIME icon names replace `/` with `-`, for
example `text/x-python` → `text-x-python`. The theme includes aliases for common
MIME spellings. Custom disk-image names are also available for applications
that distinguish VDI, QCOW and raw disk files themselves.

## Add or change an icon

1. Choose the existing freedesktop/GTK name where possible. Use lowercase names
   and put the SVG in the appropriate directory.
2. Edit the hand-authored drawing catalog in `tools/build_icons.py`, then run
   `python3 -B tools/build_icons.py`. Its helpers share the sheet and folder paths
   and serialize SVG markup; all geometry is explicitly drawn in the catalog.
   Use `aliases()` when multiple names should resolve to exactly the same drawing.
3. Keep the generated SVGs alongside the catalog. Direct SVG edits work, but
   must also be reflected in the catalog to survive regeneration. The builder
   overwrites catalog entries and does not delete extra SVGs; delete retired
   files explicitly.
4. Run `make check test sheet`. Inspect `sheet.html` at 16, 24 and 48 pixels,
   on both backgrounds. The sheet is self-contained and works offline.

If adding a directory, list it in `Directories` in `index.theme`, give it a
section with `Size=24`, `MinSize=8`, `MaxSize=512`, `Type=Scalable` and the correct
`Context`, and extend the checker's category mapping if necessary.

## Checks and contact sheet

```sh
make check   # Parse every SVG, validate its style, and check theme metadata
make test    # Exercise valid and invalid SVGs and theme indexes via the CLI
make sheet   # Generate sheet.html: every icon at three sizes on two backgrounds
```

The checker prints counts for every directory and reports each invalid file
with the reason before exiting with status 1. Tests create temporary fixtures
inside this repository and remove them afterwards. The checker can also inspect
an installed copy: `python3 -B tools/check.py /path/to/Manzolo`.

## License

The drawings and tools are licensed under the [MIT License](LICENSE).
