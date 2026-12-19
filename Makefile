PYTHON ?= python3
PREFIX ?= $(HOME)/.local
DESTDIR ?=
THEME_DIR = $(DESTDIR)$(PREFIX)/share/icons/Manzolo
DARK_DIR = $(DESTDIR)$(PREFIX)/share/icons/Manzolo-Dark

.PHONY: check test sheet install uninstall

check:
	$(PYTHON) -B tools/check.py

test:
	$(PYTHON) -B -m unittest discover -s tools -p 'test_*.py' -v

sheet:
	$(PYTHON) -B tools/sheet.py

install: check
	install -d "$(THEME_DIR)"
	cp -R scalable "$(THEME_DIR)/"
	install -m 644 index.theme LICENSE "$(THEME_DIR)/"
	$(PYTHON) -B tools/dark.py . "$(DARK_DIR)"
	@if command -v gtk-update-icon-cache >/dev/null 2>&1; then \
		gtk-update-icon-cache -f -t "$(THEME_DIR)"; \
		gtk-update-icon-cache -f -t "$(DARK_DIR)"; \
	fi

uninstall:
	rm -rf -- "$(THEME_DIR)" "$(DARK_DIR)"
