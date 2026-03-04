"""Configuration and defaults management."""

from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parent
FONTS_DIR = PACKAGE_DIR / "fonts"


def available_fonts() -> list[str]:
    """Return sorted list of available font names (without .ttf extension)."""
    return sorted(p.stem for p in FONTS_DIR.glob("*.ttf"))


def resolve_font(name: str) -> Path:
    """Resolve a font name to an absolute TTF path.

    Accepts either an absolute path to a .ttf file or a font name
    (without extension) from the bundled fonts directory.
    """
    path = Path(name)
    if path.suffix == ".ttf" and path.is_absolute() and path.exists():
        return path

    bundled = FONTS_DIR / f"{name}.ttf"
    if bundled.exists():
        return bundled

    fonts = available_fonts()
    raise FileNotFoundError(
        f"Font {name!r} not found. Available fonts: {', '.join(fonts)}"
    )
