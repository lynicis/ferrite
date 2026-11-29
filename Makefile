.PHONY: all preview install clean

all:
	@python3 scripts/generate.py

preview:
	@python3 scripts/preview.py

install: all
	@bash scripts/install.sh $(TARGET)

clean:
	@rm -rf dist
	@echo "removed dist/"
