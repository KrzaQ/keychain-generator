"""Command-line interface for gen_keychain."""

import click


@click.command()
@click.argument("text")
@click.option("--font", default="CinzelDecorative-Regular", help="Font name (without .ttf)")
@click.option("--style", type=click.Choice(["inlay", "raised", "engraved"]), default="inlay")
@click.option("-o", "--output", default="keychain.3mf", help="Output file path")
@click.option("-d", "--defaults", "defaults_file", default=None, help="YAML defaults file")
def main(text: str, font: str, style: str, output: str, defaults_file: str | None) -> None:
    """Generate a multi-material 3MF keychain with TEXT."""
    click.echo(f"Generating keychain: {text!r} (font={font}, style={style}, output={output})")
