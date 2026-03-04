# gen_keychain — Implementation Plan

## Phase 1: Project Setup ✓
- [x] Set up Python project structure (pyproject.toml, src layout, uv)
- [x] Makefile with common targets (run, interactive, etc.)
- [x] Evaluate and choose between CadQuery and build123d → **build123d**
- [x] Install dependencies via uv (build123d 0.10.0, lib3mf 2.5.0, pyyaml, click)
- [x] Bundle default fonts (6 TTF, ~400KB total, all OFL)

## Phase 2+3: Core Geometry & Text Style Modes ✓
- [x] Rounded rectangle with configurable corner radius
- [x] Text rendering from TTF fonts → 2D sketch booleans → extruded solids
- [x] Auto-sizing: measure text bounding box, add border padding, determine plate size
- [x] Keyring hole with protruding tab/lobe on configurable edge (left/right/top)
- [x] Boolean operations: 2D sketch subtract before extrude (cleaner than 3D booleans)
- [x] **Flat/Inlay (default):** base with text cutout + text plug bodies, configurable depth vs full-through
- [x] **Raised:** text body on top of base
- [x] **Engraved:** text subtracted from base via 3D boolean, no second body
- [x] All 6 bundled fonts verified working
- [x] Font resolution helper (`config.resolve_font`)

## Phase 4: Multi-Material 3MF Export ✓
- [x] Mesher tessellates geometry, lib3mf builds component-based 3MF structure
- [x] Standard 3MF: BaseMaterialGroup with per-object `pid`/`pindex` (PrusaSlicer/Orca)
- [x] Bambu Studio: proprietary `model_settings.config` with per-part extruder assignment
- [x] Part IDs in model_settings match mesh object resource IDs in the 3MF
- [x] STL export supported (single material fallback)
- [x] Verified in Bambu Studio — base=extruder 1, text=extruder 2

## Phase 5: CLI Interface & Configuration ✓
- [x] Click CLI with all KeychainParams fields as options (all default=None for merging)
- [x] Defaults file support: `-d defaults.yaml` loads parameter defaults
  - Priority: CLI flags > defaults.yaml > built-in defaults
  - Two memorable flags: `-d` (defaults file), `-o` (output path)
- [x] Sensible built-in defaults for everything except text
- [x] `--list-fonts` flag prints available bundled fonts and exits

## Phase 6: Interactive Mode ✓
- [x] `--interactive` flag with `make interactive` target
- [x] Guided prompts: text, font (numbered list), style, output path
- [x] Tweak-and-regenerate loop with menu (change text/font/style/output, adjust geometry sub-menu, regenerate)
- [x] Geometry sub-menu shows all numeric params with current values

## Phase 7: Polish
- [ ] Test with various text lengths (single char, long strings, newlines)
- [ ] Validate 3MF files (lib3mf validator + slicer import)
- [ ] README with usage examples
- [ ] Consider: preview mode (render PNG of the keychain)

## Resolved Questions
- CadQuery vs build123d → **build123d** (better TTF text support, modern API, RectangleRounded primitive)
- Font bundle → 6 OFL fonts: Cinzel Decorative (Regular+Bold), MedievalSharp, Pirata One, UnifrakturCook, Germania One
- lib3mf Python bindings → **mature** (v2.5.0, pip-installable, multi-material support via BaseMaterialGroup)
- Bambu Studio 3MF compat → ignores standard BaseMaterialGroup; uses proprietary `Metadata/model_settings.config` with per-part `<metadata key="extruder" value="N"/>` for filament assignment
