# gen_keychain

Multi-material 3MF keychain generator with customizable text.

## Project Overview

Python CLI tool that generates 3MF files containing two-material keychains:
a rounded rectangle base with text in a second material. Designed for
multi-color/multi-material 3D printing.

## Tech Stack

- Python 3, managed with uv
- CadQuery / build123d for CAD geometry
- lib3mf for multi-material 3MF export
- Bundled OFL-licensed fonts (Cinzel Decorative, gothic/medieval options)
- Makefile for common tasks (run, interactive, etc.)

## Key Concepts

### Text Styles
- **Flat/Inlay (default):** Text is boolean-subtracted from the base and filled
  with a second body of the same shape. Two interlocking pieces, flush surface.
  Configurable inlay depth (default: full plate thickness).
- **Raised:** Text body sits on top of the base. Simplest geometry.
- **Engraved:** Text is subtracted from the base, cavity left empty. Single material.

### Geometry
- Base: rounded rectangle, auto-sized to fit text + configurable border padding
- Hole: configurable edge (left/right/top), with a protruding tab/lobe that
  follows the keychain contour
- Corner radius: fraction of shorter dimension (default 25%)

### Multi-material 3MF
The 3MF contains two bodies (base with text cutout + text plugs) assigned to
different material IDs. Slicers (PrusaSlicer, Bambu Studio, Orca) import them
as separate parts with separate filament assignments.

## Conventions

- Keep dependencies minimal
- Bundle fonts in the repo (OFL-licensed)
- CLI interface with sensible defaults for all parameters
