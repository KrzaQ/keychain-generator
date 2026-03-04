# gen_keychain — Implementation Plan

## Phase 1: Project Setup
- [ ] Set up Python project structure (pyproject.toml, src layout, uv)
- [ ] Makefile with common targets (run, interactive, etc.)
- [ ] Evaluate and choose between CadQuery and build123d
- [ ] Install dependencies via uv (cadquery/build123d, lib3mf)
- [ ] Bundle default fonts (Cinzel Decorative + 2-3 gothic/medieval fonts)
- [ ] Verify font licensing (all must be OFL)

## Phase 2: Core Geometry
- [ ] Rounded rectangle with configurable corner radius
- [ ] Text rendering from TTF fonts → 2D polygons → extruded 3D solids
- [ ] Auto-sizing: measure text bounding box, add border padding, determine plate size
- [ ] Keyring hole with protruding tab/lobe on configurable edge (left/right/top)
- [ ] Boolean operations: subtract text from base (for inlay/engraved modes)

## Phase 3: Text Style Modes
- [ ] **Flat/Inlay (default):** base with text cutout + text plug bodies, configurable depth vs full-through
- [ ] **Raised:** text body on top of base, no booleans needed
- [ ] **Engraved:** text subtracted from base, no second body

## Phase 4: Multi-Material 3MF Export
- [ ] Use lib3mf to package two bodies with distinct material IDs
- [ ] Verify output loads correctly in PrusaSlicer / Bambu Studio
- [ ] Fallback: also support STL export (single material, for engraved/raised)

## Phase 5: CLI Interface & Configuration
- [ ] argparse/click CLI with all parameters:
  - `text` (required), `font`, `font_size` (optional, auto if omitted)
  - `style` (raised/engraved/inlay), `inlay_depth`
  - `border_x`, `border_y`, `plate_thickness`, `corner_radius`
  - `hole_edge`, `hole_diameter`
  - `output` path
- [ ] Defaults file support: `-d defaults.yaml` loads parameter defaults
  - Priority: CLI flags > defaults.yaml > built-in defaults
  - Two memorable flags: `-d` (defaults file), `-o` (output path)
  - All other params available as flags for one-off overrides
- [ ] Sensible built-in defaults for everything except text
- [ ] List available bundled fonts

## Phase 6: Interactive Mode
- [ ] `make interactive` target (or `uv run gen_keychain --interactive`)
- [ ] Guided prompts: ask for text, font (show list), style, colors, sizing
- [ ] Live preview of parameter choices before generating
- [ ] Option to tweak and regenerate without restarting

## Phase 7: Polish
- [ ] Test with various text lengths (single char, long strings, newlines)
- [ ] Validate 3MF files (lib3mf validator + slicer import)
- [ ] README with usage examples
- [ ] Consider: preview mode (render PNG of the keychain)

## Open Questions
- CadQuery vs build123d — need to evaluate which handles text-to-mesh better
  and has better lib3mf interop
- Exact font bundle — need to verify which medieval fonts are available on
  Google Fonts with OFL license
- Whether lib3mf Python bindings are mature enough or if we need to write
  the 3MF XML directly (it's just a zip with XML)
