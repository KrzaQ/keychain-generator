"""Command-line interface for gen_keychain."""

from __future__ import annotations

import dataclasses
from pathlib import Path

import click
import yaml

from gen_keychain.config import available_fonts
from gen_keychain.export import export_keychain
from gen_keychain.geometry import KeychainParams, build_keychain


# Mapping from CLI option names to KeychainParams field names
_CLI_TO_PARAM = {
    "font": "font",
    "font_size": "font_size",
    "style": "style",
    "plate_thickness": "plate_thickness",
    "border_x": "border_x",
    "border_y": "border_y",
    "corner_radius": "corner_radius_fraction",
    "hole_edge": "hole_edge",
    "hole_diameter": "hole_diameter",
    "inlay_depth": "inlay_depth",
}


def _load_defaults(path: str) -> dict:
    """Load a YAML defaults file, returning a dict of KeychainParams fields."""
    with open(path) as f:
        raw = yaml.safe_load(f) or {}
    return {k: v for k, v in raw.items() if v is not None}


def _build_params(text: str, cli_opts: dict, defaults_file: str | None) -> KeychainParams:
    """Merge CLI options, YAML defaults, and built-in defaults into KeychainParams."""
    # Start with dataclass defaults
    fields = {f.name: f.default for f in dataclasses.fields(KeychainParams) if f.name != "text"}

    # Overlay YAML defaults
    if defaults_file:
        yaml_defaults = _load_defaults(defaults_file)
        for k, v in yaml_defaults.items():
            if k in fields:
                fields[k] = v

    # Overlay explicit CLI flags (non-None)
    for cli_name, param_name in _CLI_TO_PARAM.items():
        if cli_opts.get(cli_name) is not None:
            fields[param_name] = cli_opts[cli_name]

    return KeychainParams(text=text, **fields)


def _print_fonts() -> None:
    fonts = available_fonts()
    click.echo("Available fonts:")
    for f in fonts:
        click.echo(f"  {f}")


@click.command()
@click.argument("text", required=False)
@click.option("--font", default=None, help="Font name or absolute path to .ttf")
@click.option("--font-size", type=float, default=None, help="Font size in mm (auto if omitted)")
@click.option(
    "--style",
    type=click.Choice(["inlay", "raised", "engraved"], case_sensitive=False),
    default=None,
    help="Text style",
)
@click.option("--plate-thickness", type=float, default=None, help="Base thickness (mm)")
@click.option("--border-x", type=float, default=None, help="Horizontal border (mm)")
@click.option("--border-y", type=float, default=None, help="Vertical border (mm)")
@click.option("--corner-radius", type=float, default=None, help="Corner radius fraction (0-0.5)")
@click.option(
    "--hole-edge",
    type=click.Choice(["left", "right", "top"], case_sensitive=False),
    default=None,
    help="Keyring hole position",
)
@click.option("--hole-diameter", type=float, default=None, help="Keyring hole diameter (mm)")
@click.option("--inlay-depth", type=float, default=None, help="Inlay depth (mm, default: 1.0)")
@click.option("--full-inlay", is_flag=True, help="Full-thickness inlay (overrides --inlay-depth)")
@click.option("-o", "--output", default=None, help="Output file path (default: keychain.3mf)")
@click.option("-d", "--defaults", "defaults_file", default=None, help="YAML defaults file")
@click.option("--list-fonts", is_flag=True, help="List available fonts and exit")
@click.option("--interactive", is_flag=True, help="Interactive mode with guided prompts")
@click.option("--web", is_flag=True, help="Launch web UI server")
@click.option("--host", default="127.0.0.1", help="Web server host (default: 127.0.0.1)")
@click.option("--port", type=int, default=34720, help="Web server port (default: 34720)")
def main(
    text: str | None,
    list_fonts: bool,
    interactive: bool,
    web: bool,
    host: str,
    port: int,
    defaults_file: str | None,
    output: str | None,
    full_inlay: bool,
    **cli_opts,
) -> None:
    """Generate a multi-material 3MF keychain with TEXT."""
    if list_fonts:
        _print_fonts()
        return

    if web:
        from gen_keychain.server import create_app

        app = create_app()
        app.run(host=host, port=port, debug=True)
        return

    if interactive:
        from gen_keychain.interactive import run_interactive

        run_interactive()
        return

    if not text:
        raise click.UsageError("Missing argument 'TEXT'.")

    # Resolve output path: CLI > YAML > built-in default
    if output is None and defaults_file:
        yaml_data = yaml.safe_load(open(defaults_file)) or {}
        output = yaml_data.get("output", "keychain.3mf")
    output = output or "keychain.3mf"

    params = _build_params(text, cli_opts, defaults_file)
    if full_inlay:
        params = dataclasses.replace(params, inlay_depth=None)
    result = build_keychain(params)
    export_keychain(result, output)
    click.echo(f"Wrote {output}")
