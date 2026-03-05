"""Interactive TUI for keychain generation using questionary."""

from __future__ import annotations

import dataclasses

import questionary

from gen_keychain.config import available_fonts
from gen_keychain.export import export_keychain
from gen_keychain.geometry import KeychainParams, build_keychain

_STYLES = ["inlay", "raised", "engraved"]
_HOLE_EDGES = ["left", "right", "top"]

_GEOMETRY_PARAMS = [
    ("font_size", "Font size (mm, empty=auto)", float, True),
    ("plate_thickness", "Plate thickness (mm)", float, False),
    ("border_x", "Horizontal border (mm)", float, False),
    ("border_y", "Vertical border (mm)", float, False),
    ("corner_radius_fraction", "Corner radius fraction (0-0.5)", float, False),
    ("hole_edge", "Hole position", str, False),
    ("hole_diameter", "Hole diameter (mm)", float, False),
    ("inlay_depth", "Inlay depth (mm, empty=full)", float, True),
]


def _display_val(val, label="auto") -> str:
    return label if val is None else str(val)


def _generate(params: KeychainParams, output: str) -> None:
    result = build_keychain(params)
    export_keychain(result, output)
    print(f"Wrote {output}")


def _prompt_geometry(params: KeychainParams) -> KeychainParams:
    """Geometry sub-menu: pick params to change, loop until Back."""
    d = dataclasses.asdict(params)
    while True:
        choices = [
            f"{label}: {_display_val(d[key], 'full' if key == 'inlay_depth' else 'auto')}"
            for key, label, _, _ in _GEOMETRY_PARAMS
        ] + ["Back"]

        pick = questionary.select("Adjust geometry:", choices=choices).ask()
        if pick is None or pick == "Back":
            break

        # Find which param was selected
        idx = choices.index(pick)
        key, label, typ, nullable = _GEOMETRY_PARAMS[idx]

        if key == "hole_edge":
            val = questionary.select(
                "Hole position:", choices=_HOLE_EDGES, default=d[key]
            ).ask()
            if val is not None:
                d[key] = val
        else:
            raw = questionary.text(
                f"{label}:", default=_display_val(d[key], "full" if key == "inlay_depth" else "auto")
            ).ask()
            if raw is None:
                continue
            if nullable and raw in ("", "auto", "full"):
                d[key] = None
            else:
                try:
                    d[key] = typ(raw)
                except ValueError:
                    print(f"Invalid value: {raw!r}")

    return KeychainParams(**d)


def run_interactive() -> None:
    """Run the interactive keychain generator."""
    print("=== Keychain Generator ===\n")
    fonts = available_fonts()

    # Initial prompts
    text = questionary.text("Text:").ask()
    if not text:
        return

    font = questionary.select(
        "Font:", choices=fonts, default="CinzelDecorative-Regular"
    ).ask()
    if font is None:
        return

    style = questionary.select(
        "Style:", choices=_STYLES, default="inlay"
    ).ask()
    if style is None:
        return

    output = questionary.text("Output file:", default="keychain.3mf").ask()
    if output is None:
        return

    params = KeychainParams(text=text, font=font, style=style)
    _generate(params, output)

    # Tweak loop
    while True:
        action = questionary.select("What next?", choices=[
            "Change text",
            "Change font",
            "Change style",
            "Change output path",
            "Adjust geometry",
            "Regenerate",
            "Quit",
        ]).ask()

        if action is None or action == "Quit":
            break
        elif action == "Change text":
            val = questionary.text("Text:", default=params.text).ask()
            if val:
                params = dataclasses.replace(params, text=val)
        elif action == "Change font":
            val = questionary.select(
                "Font:", choices=fonts, default=params.font
            ).ask()
            if val:
                params = dataclasses.replace(params, font=val)
        elif action == "Change style":
            val = questionary.select(
                "Style:", choices=_STYLES, default=params.style
            ).ask()
            if val:
                params = dataclasses.replace(params, style=val)
        elif action == "Change output path":
            val = questionary.text("Output file:", default=output).ask()
            if val:
                output = val
        elif action == "Adjust geometry":
            params = _prompt_geometry(params)
        elif action == "Regenerate":
            _generate(params, output)
