# gen_keychain

Multi-material 3MF keychain generator for 3D printing. Generates rounded-rectangle keychains with customizable text, fonts, and geometry — ready for multi-color/multi-material slicers (PrusaSlicer, Bambu Studio, OrcaSlicer).

## Quick Start

Prerequisites: Python 3.10+, [uv](https://docs.astral.sh/uv/)

```bash
make install        # install dependencies
make fonts          # download bundled fonts
uv run gen-keychain "Hello"   # → keychain.3mf
```

## Usage

```bash
# Basic
uv run gen-keychain "Hello"

# With options
uv run gen-keychain "Hello" --font BebasNeue-Regular --style raised -o hello.3mf

# Interactive TUI
uv run gen-keychain --interactive

# List available fonts
uv run gen-keychain --list-fonts

# Web UI
make web-install && make web-build && make web
```

## CLI Options

| Option | Default | Description |
|--------|---------|-------------|
| `--font` | CinzelDecorative-Regular | Font name or absolute path to .ttf |
| `--font-size` | auto | Font size in mm |
| `--style` | inlay | Text style: `inlay`, `raised`, `engraved` |
| `--plate-thickness` | 3.0 | Base plate thickness in mm |
| `--border-x` | 4.0 | Horizontal border padding in mm |
| `--border-y` | 3.0 | Vertical border padding in mm |
| `--corner-radius` | 0.25 | Corner radius as fraction of shorter side (0–0.5) |
| `--hole-edge` | left | Keyring hole position: `left`, `right`, `top` |
| `--hole-diameter` | 5.0 | Keyring hole diameter in mm |
| `--inlay-depth` | full | Inlay depth in mm (full plate thickness if omitted) |
| `-o, --output` | keychain.3mf | Output file path (.3mf or .stl) |
| `-d, --defaults` | — | YAML file with default parameter values |
| `--interactive` | — | Launch interactive TUI mode |
| `--web` | — | Launch web UI server |
| `--host` | 127.0.0.1 | Web server bind address |
| `--port` | 34720 | Web server port |

## Text Styles

- **Inlay** (default) — text is cut into the base and filled with a second body, creating a flush two-material surface. Depth is configurable.
- **Raised** — text sits on top of the base as a separate body.
- **Engraved** — text is carved into the base as an empty cavity. Single material.

## Fonts

25 OFL-licensed fonts are bundled, optimized for FDM printing (thick strokes, clean geometry). Run `--list-fonts` to see them. You can also use any TTF file by passing its absolute path to `--font`.

## Web UI

The web interface provides a graphical font preview grid, style/format pickers, and geometry controls.

```bash
make web-install    # install npm dependencies
make web-build      # build Vue SPA
make web            # start server at http://127.0.0.1:34720
```

For development with hot-reload:

```bash
make web-dev        # starts Flask + Vite dev server
```

## Configuration

Use a YAML file to set defaults, then override with CLI flags:

```bash
uv run gen-keychain "Hello" -d defaults.yaml --style raised
```

```yaml
# defaults.yaml
font: MedievalSharp
style: inlay
plate_thickness: 4.0
border_x: 5.0
border_y: 4.0
```

## Makefile Targets

| Target | Description |
|--------|-------------|
| `make run TEXT="Hello"` | Generate keychain |
| `make interactive` | Interactive TUI mode |
| `make list-fonts` | List bundled fonts |
| `make install` | Install Python dependencies |
| `make fonts` | Download bundled fonts from Google Fonts |
| `make clean` | Remove build artifacts and generated files |
| `make web` | Start web server |
| `make web-dev` | Start dev servers (Flask + Vite) |
| `make web-install` | Install web dependencies |
| `make web-build` | Build web SPA for production |

## License

MIT. Bundled fonts are licensed under the [SIL Open Font License](src/gen_keychain/fonts/OFL.txt).
