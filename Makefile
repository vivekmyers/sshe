PREFIX ?= $(HOME)/.local
BINDIR ?= $(PREFIX)/bin
PYTHON ?= python3

.PHONY: all install uninstall test
all:
	@printf '%s\n' 'sshe is a script. Run make install or make test.'

install:
	install -d "$(DESTDIR)$(BINDIR)"
	install -m 0755 sshe "$(DESTDIR)$(BINDIR)/sshe"

uninstall:
	rm -f "$(DESTDIR)$(BINDIR)/sshe"

test:
	$(PYTHON) tests/test_sshe.py -v
