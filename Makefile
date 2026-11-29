.PHONY: all preview install clean release vsix

all:
	@python3 scripts/generate.py

preview:
	@python3 scripts/preview.py

install: all
	@bash scripts/install.sh $(TARGET)

# Zip dist/ and stamp it with the version in VERSION.
release: all
	@bash scripts/release.sh

# Package the VS Code extension for sharing.
vsix: all
	@cd dist/vscode/$(shell python3 -c "import json;print(json.load(open('palette.json'))['name'])")-theme && npx --yes @vscode/vsce package

clean:
	@rm -rf dist
	@echo "removed dist/"
