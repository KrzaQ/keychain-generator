"""CAD geometry generation using build123d."""

from __future__ import annotations

from dataclasses import dataclass, field

from build123d import (
    Align,
    BuildPart,
    BuildSketch,
    Circle,
    Location,
    Locations,
    Mode,
    Part,
    Plane,
    RectangleRounded,
    Text,
    Vector,
    extrude,
)

from gen_keychain.config import resolve_font

# Wall thickness around the keyring hole
HOLE_WALL_THICKNESS = 2.0

# Default font size when auto-sizing
DEFAULT_FONT_SIZE = 10.0

# Raised text height
RAISED_HEIGHT = 0.8


@dataclass
class KeychainParams:
    """All parameters needed to generate a keychain."""

    text: str
    font: str = "CinzelDecorative-Regular"
    font_size: float | None = None  # None = auto (DEFAULT_FONT_SIZE)
    style: str = "inlay"  # inlay | raised | engraved
    plate_thickness: float = 3.0
    border_x: float = 4.0
    border_y: float = 3.0
    corner_radius_fraction: float = 0.25
    hole_edge: str = "left"  # left | right | top
    hole_diameter: float = 5.0
    inlay_depth: float | None = None  # None = full thickness


@dataclass
class Layout:
    """Computed layout dimensions."""

    plate_width: float
    plate_height: float
    corner_radius: float
    font_size: float
    text_width: float
    text_height: float
    hole_center_x: float
    hole_center_y: float
    tab_radius: float
    tab_center_x: float
    tab_center_y: float


@dataclass
class KeychainResult:
    """Output from build_keychain."""

    base_solid: Part
    text_solid: Part | None  # None for engraved mode
    params: KeychainParams


def _compute_layout(params: KeychainParams) -> Layout:
    """Measure text and compute all layout dimensions."""
    font_path = str(resolve_font(params.font))
    font_size = params.font_size or DEFAULT_FONT_SIZE

    # Render text to measure bounding box
    text_sketch = Text(
        params.text, font_size, font_path=font_path, align=(Align.CENTER, Align.CENTER)
    )
    bbox = text_sketch.bounding_box()
    text_width = bbox.size.X
    text_height = bbox.size.Y

    # Tab dimensions
    tab_radius = params.hole_diameter / 2 + HOLE_WALL_THICKNESS

    # Plate dimensions (text + borders + tab allowance)
    plate_width = text_width + 2 * params.border_x + tab_radius
    plate_height = max(text_height + 2 * params.border_y, 2 * tab_radius)

    corner_radius = min(plate_width, plate_height) * params.corner_radius_fraction

    # Hole and tab positioning
    if params.hole_edge == "left":
        tab_center_x = -plate_width / 2
        tab_center_y = 0.0
        hole_center_x = tab_center_x
        hole_center_y = 0.0
    elif params.hole_edge == "right":
        tab_center_x = plate_width / 2
        tab_center_y = 0.0
        hole_center_x = tab_center_x
        hole_center_y = 0.0
    elif params.hole_edge == "top":
        tab_center_x = 0.0
        tab_center_y = plate_height / 2
        hole_center_x = 0.0
        hole_center_y = tab_center_y
    else:
        raise ValueError(f"Invalid hole_edge: {params.hole_edge!r}")

    # Offset text center away from the tab so it's centered in the remaining space
    # (handled by text placement in build functions, not here)

    return Layout(
        plate_width=plate_width,
        plate_height=plate_height,
        corner_radius=corner_radius,
        font_size=font_size,
        text_width=text_width,
        text_height=text_height,
        hole_center_x=hole_center_x,
        hole_center_y=hole_center_y,
        tab_radius=tab_radius,
        tab_center_x=tab_center_x,
        tab_center_y=tab_center_y,
    )


def _text_offset_x(params: KeychainParams, layout: Layout) -> float:
    """Compute X offset to center text in the plate area excluding the tab."""
    if params.hole_edge == "left":
        return layout.tab_radius / 2
    elif params.hole_edge == "right":
        return -layout.tab_radius / 2
    return 0.0


def _text_offset_y(params: KeychainParams, layout: Layout) -> float:
    """Compute Y offset to center text in the plate area excluding the tab."""
    if params.hole_edge == "top":
        return -layout.tab_radius / 2
    return 0.0


def _build_base_sketch(params: KeychainParams, layout: Layout, subtract_text: bool):
    """Build the base 2D sketch: rounded rect + tab - hole [- text].

    Must be called inside a BuildSketch context.
    """
    font_path = str(resolve_font(params.font))

    # Main plate
    RectangleRounded(layout.plate_width, layout.plate_height, layout.corner_radius)

    # Tab lobe (union)
    with Locations((layout.tab_center_x, layout.tab_center_y)):
        Circle(layout.tab_radius, mode=Mode.ADD)

    # Hole (subtract)
    with Locations((layout.hole_center_x, layout.hole_center_y)):
        Circle(params.hole_diameter / 2, mode=Mode.SUBTRACT)

    # Optionally subtract text
    if subtract_text:
        tx = _text_offset_x(params, layout)
        ty = _text_offset_y(params, layout)
        with Locations((tx, ty)):
            Text(
                params.text,
                layout.font_size,
                font_path=font_path,
                align=(Align.CENTER, Align.CENTER),
                mode=Mode.SUBTRACT,
            )


def _build_text_solid(params: KeychainParams, layout: Layout, height: float) -> Part:
    """Build the text as a standalone extruded solid."""
    font_path = str(resolve_font(params.font))
    tx = _text_offset_x(params, layout)
    ty = _text_offset_y(params, layout)

    with BuildPart() as text_part:
        with BuildSketch():
            with Locations((tx, ty)):
                Text(
                    params.text,
                    layout.font_size,
                    font_path=font_path,
                    align=(Align.CENTER, Align.CENTER),
                )
        extrude(amount=height)

    # Fuse individual glyph solids into a single solid so the exporter
    # writes one mesh object instead of one per letter
    return text_part.part


def build_keychain(params: KeychainParams) -> KeychainResult:
    """Generate keychain geometry from parameters."""
    layout = _compute_layout(params)
    inlay_depth = params.inlay_depth or params.plate_thickness

    if params.style == "inlay":
        full_through = inlay_depth >= params.plate_thickness

        if full_through:
            # 2D sketch subtract — clean full-through cutout
            with BuildPart() as base_part:
                with BuildSketch():
                    _build_base_sketch(params, layout, subtract_text=True)
                extrude(amount=params.plate_thickness)
        else:
            # 3D boolean subtract from top — partial-depth pocket
            with BuildPart() as base_part:
                with BuildSketch():
                    _build_base_sketch(params, layout, subtract_text=False)
                extrude(amount=params.plate_thickness)

                with BuildSketch(Plane.XY.offset(params.plate_thickness)):
                    font_path = str(resolve_font(params.font))
                    tx = _text_offset_x(params, layout)
                    ty = _text_offset_y(params, layout)
                    with Locations((tx, ty)):
                        Text(
                            params.text,
                            layout.font_size,
                            font_path=font_path,
                            align=(Align.CENTER, Align.CENTER),
                        )
                extrude(amount=-inlay_depth, mode=Mode.SUBTRACT)

        # Text plug
        text_z_offset = params.plate_thickness - inlay_depth
        text_solid = _build_text_solid(params, layout, inlay_depth)
        if text_z_offset > 0:
            text_solid = text_solid.moved(Location(Vector(0, 0, text_z_offset)))

        return KeychainResult(
            base_solid=base_part.part,
            text_solid=text_solid,
            params=params,
        )

    elif params.style == "raised":
        # Base: full plate (no text cutout)
        with BuildPart() as base_part:
            with BuildSketch():
                _build_base_sketch(params, layout, subtract_text=False)
            extrude(amount=params.plate_thickness)

        # Text: sits on top
        text_solid = _build_text_solid(params, layout, RAISED_HEIGHT)
        text_solid = text_solid.moved(Location(Vector(0, 0, params.plate_thickness)))

        return KeychainResult(
            base_solid=base_part.part,
            text_solid=text_solid,
            params=params,
        )

    elif params.style == "engraved":
        # Base with text subtracted (partial depth)
        engrave_depth = min(inlay_depth, params.plate_thickness - 0.4)

        with BuildPart() as base_part:
            # Full plate first
            with BuildSketch():
                _build_base_sketch(params, layout, subtract_text=False)
            extrude(amount=params.plate_thickness)

            # Subtract text from top
            with BuildSketch(Plane.XY.offset(params.plate_thickness)):
                font_path = str(resolve_font(params.font))
                tx = _text_offset_x(params, layout)
                ty = _text_offset_y(params, layout)
                with Locations((tx, ty)):
                    Text(
                        params.text,
                        layout.font_size,
                        font_path=font_path,
                        align=(Align.CENTER, Align.CENTER),
                    )
            extrude(amount=-engrave_depth, mode=Mode.SUBTRACT)

        return KeychainResult(
            base_solid=base_part.part,
            text_solid=None,
            params=params,
        )

    else:
        raise ValueError(f"Invalid style: {params.style!r}")
