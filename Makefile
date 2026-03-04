.PHONY: run interactive install clean fonts list-fonts

TEXT ?= "Hello"

run:
	uv run gen-keychain $(TEXT)

interactive:
	uv run gen-keychain --interactive

install:
	uv sync

clean:
	rm -rf dist/ build/ *.egg-info
	find . -type d -name __pycache__ -exec rm -rf {} +
	rm -f *.3mf *.stl

list-fonts:
	@ls -1 src/gen_keychain/fonts/*.ttf 2>/dev/null | xargs -I{} basename {} .ttf

fonts:
	@echo "Downloading fonts from Google Fonts GitHub repo..."
	@mkdir -p src/gen_keychain/fonts
	@BASE="https://github.com/google/fonts/raw/main/ofl"; \
	curl -sL "$$BASE/cinzeldecorative/CinzelDecorative-Regular.ttf" -o src/gen_keychain/fonts/CinzelDecorative-Regular.ttf; \
	curl -sL "$$BASE/cinzeldecorative/CinzelDecorative-Bold.ttf" -o src/gen_keychain/fonts/CinzelDecorative-Bold.ttf; \
	curl -sL "$$BASE/medievalsharp/MedievalSharp.ttf" -o src/gen_keychain/fonts/MedievalSharp.ttf; \
	curl -sL "$$BASE/pirataone/PirataOne-Regular.ttf" -o src/gen_keychain/fonts/PirataOne-Regular.ttf; \
	curl -sL "$$BASE/unifrakturcook/UnifrakturCook-Bold.ttf" -o src/gen_keychain/fonts/UnifrakturCook-Bold.ttf; \
	curl -sL "$$BASE/germaniaone/GermaniaOne-Regular.ttf" -o src/gen_keychain/fonts/GermaniaOne-Regular.ttf; \
	curl -sL "$$BASE/cinzeldecorative/OFL.txt" -o src/gen_keychain/fonts/OFL.txt
	@echo "Done."
