# Convenience wrapper; everything also works without make:
#   PYTHONPATH=src python3 -m proccoli
#   python3 -m unittest discover -s tests

PYTHON ?= python3
PREFIX ?= /usr/local
DESTDIR ?=

# The shared library (mamadingleberry_app): the installed package, or a
# checkout beside this one, which comes first when it's there.
APP_LIBRARY ?= $(wildcard ../mamadingleberry-app/src)
export PYTHONPATH := $(if $(APP_LIBRARY),$(abspath $(APP_LIBRARY)))$(if $(PYTHONPATH),:$(PYTHONPATH))

.PHONY: all run demo worklog worklog-text test test-verbose ui-test ui-test-verbose check screenshots install uninstall deb icons man clean

all:
	@true

run:
	PYTHONPATH=src$(if $(PYTHONPATH),:$(PYTHONPATH)) $(PYTHON) -m proccoli

demo:
	PYTHONPATH=src$(if $(PYTHONPATH),:$(PYTHONPATH)) $(PYTHON) -m proccoli --demo

# The software-engineering plugin's work-log report (tests/skill_scripts.py finds it).
WORK_LOG_REPORT = $(shell $(PYTHON) tests/skill_scripts.py project_overview_report.py)

worklog:        # the work-log report (the software-engineering plugin's script)
	$(PYTHON) $(WORK_LOG_REPORT)

worklog-text:
	$(PYTHON) $(WORK_LOG_REPORT) --text

# The tests that need no display. Quiet: one line when all pass, else each
# failure in short (tools/software-engineering/run_quiet.py, from the plugin); test-verbose prints every test.
test:
	@$(PYTHON) tools/software-engineering/run_quiet.py tests

test-verbose:
	$(PYTHON) -m unittest discover -s tests -v

# All tests, the widget and window tests too, on a private headless display.
# Screenshots are their own target (make screenshots), for visual changes.
ui-test:
	@tests/run-headless.sh $(PYTHON) tools/software-engineering/run_quiet.py tests

ui-test-verbose:
	tests/run-headless.sh $(PYTHON) -m unittest discover -s tests -v

# Everything, quietly: what to run before saying a change is done.
check: ui-test

# The README's and the user guide's screenshots, from the made-up demo
# computer only (never this machine's own hardware or processes): shoot
# every scene, then keep the documentation's, each in light and dark
# (tests/test_meta.py says if docs/screenshots holds any other).
screenshots:
	tests/run-headless.sh $(PYTHON) tests/ui/shoot.py tests/ui/out
	mkdir -p docs/screenshots
	for shot in $$($(PYTHON) tests/ui/shoot.py --doc-names); do \
		[ ! -f tests/ui/out/$$shot.png ] || cp tests/ui/out/$$shot.png docs/screenshots/; done

install:
	PREFIX="$(PREFIX)" DESTDIR="$(DESTDIR)" packaging/install.sh

uninstall:
	PREFIX="$(PREFIX)" DESTDIR="$(DESTDIR)" packaging/install.sh --uninstall

deb:
	packaging/build-deb.sh

man:
	$(PYTHON) packaging/make-man.py

icons:
	$(PYTHON) packaging/make-logo.py
	$(PYTHON) packaging/render-icons.py

clean:
	rm -rf build dist
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
