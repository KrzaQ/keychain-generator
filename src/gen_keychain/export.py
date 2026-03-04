"""3MF and STL export for keychain models."""

from __future__ import annotations

from pathlib import Path

import lib3mf
from build123d import Color
from build123d.mesher import Mesher

from gen_keychain.geometry import KeychainResult


def _add_materials(mesher: Mesher) -> None:
    """Add a BaseMaterialGroup to the Mesher's lib3mf model and assign materials."""
    model = mesher.model

    mat_group = model.AddBaseMaterialGroup()

    c_base = lib3mf.Color()
    c_base.Red, c_base.Green, c_base.Blue, c_base.Alpha = 200, 200, 200, 255
    c_text = lib3mf.Color()
    c_text.Red, c_text.Green, c_text.Blue, c_text.Alpha = 255, 0, 0, 255

    mat_id_base = mat_group.AddMaterial("base", c_base)
    mat_id_text = mat_group.AddMaterial("text", c_text)
    group_id = mat_group.GetUniqueResourceID()

    it = model.GetMeshObjects()
    while it.MoveNext():
        obj = it.GetCurrentMeshObject()
        pn = obj.GetPartNumber()
        if pn == "base":
            obj.SetObjectLevelProperty(group_id, mat_id_base)
        elif pn == "text":
            obj.SetObjectLevelProperty(group_id, mat_id_text)


def export_keychain(result: KeychainResult, output_path: str) -> None:
    """Export a KeychainResult to 3MF (multi-material) or STL.

    Format is auto-detected from the file extension.
    """
    ext = Path(output_path).suffix.lower()
    mesher = Mesher()

    result.base_solid.color = Color("white")
    result.base_solid.label = "base"
    mesher.add_shape(result.base_solid, part_number="base")

    if result.text_solid is not None and ext == ".3mf":
        result.text_solid.color = Color("red")
        result.text_solid.label = "text"
        mesher.add_shape(result.text_solid, part_number="text")
        _add_materials(mesher)

    mesher.write(output_path)
