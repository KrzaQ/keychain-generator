"""3MF and STL export for keychain models."""

from __future__ import annotations

from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, tostring
import zipfile

import lib3mf
from build123d import Color
from build123d.mesher import Mesher

from gen_keychain.geometry import KeychainResult


def _identity_transform() -> lib3mf.Transform:
    t = lib3mf.Transform()
    for i in range(4):
        for j in range(3):
            t.Fields[i][j] = 1.0 if i == j else 0.0
    return t


def _make_color(r: int, g: int, b: int, a: int = 255) -> lib3mf.Color:
    c = lib3mf.Color()
    c.Red, c.Green, c.Blue, c.Alpha = r, g, b, a
    return c


def _copy_meshes(src_model, dst_model, partnumber: str) -> list[int]:
    """Copy mesh objects with given partnumber from src to dst model."""
    mesh_ids = []
    it = src_model.GetMeshObjects()
    while it.MoveNext():
        src_obj = it.GetCurrentMeshObject()
        if src_obj.GetPartNumber() != partnumber:
            continue
        dst_obj = dst_model.AddMeshObject()
        dst_obj.SetName(partnumber)
        dst_obj.SetPartNumber(partnumber)

        for v in src_obj.GetVertices():
            pos = lib3mf.Position()
            pos.Coordinates[0] = v.Coordinates[0]
            pos.Coordinates[1] = v.Coordinates[1]
            pos.Coordinates[2] = v.Coordinates[2]
            dst_obj.AddVertex(pos)

        for t in src_obj.GetTriangleIndices():
            tri = lib3mf.Triangle()
            tri.Indices[0] = t.Indices[0]
            tri.Indices[1] = t.Indices[1]
            tri.Indices[2] = t.Indices[2]
            dst_obj.AddTriangle(tri)

        mesh_ids.append(dst_obj.GetResourceID())
    return mesh_ids


def _build_model_settings(
    composite_id: int,
    base_ids: list[int],
    text_ids: list[int],
) -> bytes:
    """Build Bambu Studio model_settings.config XML.

    This tells Bambu Studio which extruder to use for each part.
    Base parts → extruder 1, text parts → extruder 2.
    """
    config = Element("config")
    obj = SubElement(config, "object", id=str(composite_id))
    SubElement(obj, "metadata", key="name", value="Keychain")
    SubElement(obj, "metadata", key="extruder", value="1")

    text_idx = 0
    for mid in base_ids + text_ids:
        is_text = mid in text_ids
        part = SubElement(obj, "part", id=str(mid), subtype="normal_part")
        if is_text:
            text_idx += 1
            SubElement(part, "metadata", key="name", value=f"Text {text_idx}")
            SubElement(part, "metadata", key="extruder", value="2")
        else:
            SubElement(part, "metadata", key="name", value="Keychain")

    SubElement(obj, "metadata", face_count="0")

    plate = SubElement(config, "plate")
    SubElement(plate, "metadata", key="plater_id", value="1")
    SubElement(plate, "metadata", key="plater_name", value="")
    SubElement(plate, "metadata", key="locked", value="false")
    inst = SubElement(plate, "model_instance")
    SubElement(inst, "metadata", key="object_id", value=str(composite_id))
    SubElement(inst, "metadata", key="instance_id", value="0")
    SubElement(inst, "metadata", key="identify_id", value="1")

    assemble = SubElement(config, "assemble")
    SubElement(
        assemble,
        "assemble_item",
        object_id=str(composite_id),
        instance_id="0",
        transform="1 0 0 0 1 0 0 0 1 0 0 0",
        offset="0 0 0",
    )

    return b'<?xml version="1.0" encoding="UTF-8"?>\n' + tostring(config)


def _inject_bambu_metadata(
    output_path: str,
    composite_id: int,
    base_ids: list[int],
    text_ids: list[int],
) -> None:
    """Inject Bambu Studio metadata into an existing 3MF file.

    Adds model_settings.config with per-part extruder assignments
    and BambuStudio version metadata.
    """
    import tempfile
    import shutil

    settings_xml = _build_model_settings(composite_id, base_ids, text_ids)

    # Copy existing 3MF and add metadata files
    tmp = tempfile.mktemp(suffix=".3mf")
    shutil.copy2(output_path, tmp)

    with zipfile.ZipFile(tmp, "r") as zin, zipfile.ZipFile(output_path, "w") as zout:
        for item in zin.infolist():
            zout.writestr(item, zin.read(item.filename))
        zout.writestr("Metadata/model_settings.config", settings_xml)

    Path(tmp).unlink()


def _export_3mf(result: KeychainResult, output_path: str) -> None:
    """Export as multi-material 3MF with Bambu Studio compatibility.

    Builds a composite object with base and text as components, each
    assigned to a different material via both standard 3MF BaseMaterialGroup
    and Bambu Studio's proprietary model_settings.config.
    """
    identity = _identity_transform()

    # Tessellate base and text separately
    m_base = Mesher()
    result.base_solid.color = Color("white")
    m_base.add_shape(result.base_solid, part_number="base")

    has_text = result.text_solid is not None
    if has_text:
        m_text = Mesher()
        result.text_solid.color = Color("red")
        m_text.add_shape(result.text_solid, part_number="text")

    # Build a fresh lib3mf model with proper structure
    wrapper = lib3mf.get_wrapper()
    model = wrapper.CreateModel()

    # Materials (standard 3MF — for PrusaSlicer/Orca)
    mat_group = model.AddBaseMaterialGroup()
    mat_id_base = mat_group.AddMaterial("base", _make_color(200, 200, 200))
    group_id = mat_group.GetUniqueResourceID()

    if has_text:
        mat_id_text = mat_group.AddMaterial("text", _make_color(255, 0, 0))

    # Copy mesh data into new model
    base_ids = _copy_meshes(m_base.model, model, "base")
    text_ids = _copy_meshes(m_text.model, model, "text") if has_text else []

    # Assign standard 3MF materials
    for mid in base_ids:
        model.GetMeshObjectByID(mid).SetObjectLevelProperty(group_id, mat_id_base)
    for mid in text_ids:
        model.GetMeshObjectByID(mid).SetObjectLevelProperty(group_id, mat_id_text)

    # Composite object with components
    composite = model.AddComponentsObject()
    for mid in base_ids + text_ids:
        composite.AddComponent(model.GetMeshObjectByID(mid), identity)
    composite_id = composite.GetResourceID()

    # Single build item
    model.AddBuildItem(composite, identity)

    # Write base 3MF
    model.QueryWriter("3mf").WriteToFile(output_path)

    # Inject Bambu Studio metadata
    if has_text:
        _inject_bambu_metadata(output_path, composite_id, base_ids, text_ids)


def _export_stl(result: KeychainResult, output_path: str) -> None:
    """Export as single-material STL."""
    mesher = Mesher()
    result.base_solid.label = "base"
    mesher.add_shape(result.base_solid, part_number="base")
    mesher.write(output_path)


def export_keychain(result: KeychainResult, output_path: str) -> None:
    """Export a KeychainResult to 3MF (multi-material) or STL.

    Format is auto-detected from the file extension.
    """
    ext = Path(output_path).suffix.lower()
    if ext == ".3mf":
        _export_3mf(result, output_path)
    else:
        _export_stl(result, output_path)
