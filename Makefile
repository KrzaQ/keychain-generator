.PHONY: run interactive install clean fonts list-fonts web web-dev web-install web-build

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
	curl -sL "$$BASE/archivoblack/ArchivoBlack-Regular.ttf" -o src/gen_keychain/fonts/ArchivoBlack-Regular.ttf; \
	curl -sL "$$BASE/bebasneue/BebasNeue-Regular.ttf" -o src/gen_keychain/fonts/BebasNeue-Regular.ttf; \
	curl -sL "$$BASE/bungee/Bungee-Regular.ttf" -o src/gen_keychain/fonts/Bungee-Regular.ttf; \
	curl -sL "$$BASE/russoone/RussoOne-Regular.ttf" -o src/gen_keychain/fonts/RussoOne-Regular.ttf; \
	curl -sL "$$BASE/squadaone/SquadaOne-Regular.ttf" -o src/gen_keychain/fonts/SquadaOne-Regular.ttf; \
	curl -sL "$$BASE/staatliches/Staatliches-Regular.ttf" -o src/gen_keychain/fonts/Staatliches-Regular.ttf; \
	curl -sL "$$BASE/alfaslabone/AlfaSlabOne-Regular.ttf" -o src/gen_keychain/fonts/AlfaSlabOne-Regular.ttf; \
	curl -sL "$$BASE/patuaone/PatuaOne-Regular.ttf" -o src/gen_keychain/fonts/PatuaOne-Regular.ttf; \
	curl -sL "$$BASE/creteround/CreteRound-Regular.ttf" -o src/gen_keychain/fonts/CreteRound-Regular.ttf; \
	curl -sL "$$BASE/lilitaone/LilitaOne-Regular.ttf" -o src/gen_keychain/fonts/LilitaOne-Regular.ttf; \
	curl -sL "$$BASE/titanone/TitanOne-Regular.ttf" -o src/gen_keychain/fonts/TitanOne-Regular.ttf; \
	curl -sL "$$BASE/blackopsone/BlackOpsOne-Regular.ttf" -o src/gen_keychain/fonts/BlackOpsOne-Regular.ttf; \
	curl -sL "$$BASE/righteous/Righteous-Regular.ttf" -o src/gen_keychain/fonts/Righteous-Regular.ttf; \
	curl -sL "$$BASE/cinzeldecorative/OFL.txt" -o src/gen_keychain/fonts/OFL.txt
	@echo "Downloading variable font weights via Google Fonts API..."
	@for pair in "Montserrat:wght@900:Montserrat-Black" "Nunito:wght@900:Nunito-Black" "Rubik:wght@900:Rubik-Black" "Lexend:wght@900:Lexend-Black" "Orbitron:wght@900:Orbitron-Black"; do \
		family=$$(echo "$$pair" | cut -d: -f1); \
		query=$$(echo "$$pair" | cut -d: -f2); \
		outname=$$(echo "$$pair" | cut -d: -f3); \
		url=$$(curl -sH "User-Agent: Mozilla/5.0" "https://fonts.googleapis.com/css2?family=$${family}:$${query}" | grep -o 'https://[^)]*\.ttf'); \
		curl -sL "$$url" -o "src/gen_keychain/fonts/$${outname}.ttf"; \
	done
	@echo "Done."

web:
	uv run gen-keychain --web

web-dev:
	@trap 'kill 0' EXIT; \
	uv run gen-keychain --web --host 0.0.0.0 --port 34720 & \
	cd web && npx vite --host 0.0.0.0

web-install:
	cd web && npm install

web-build:
	cd web && npm run build
