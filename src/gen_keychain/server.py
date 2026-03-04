"""Flask web server for the keychain generator."""

from __future__ import annotations

import dataclasses
import io
from pathlib import Path

from flask import Flask, jsonify, request, send_file, send_from_directory

from gen_keychain.config import FONTS_DIR, available_fonts
from gen_keychain.export import export_keychain_bytes
from gen_keychain.geometry import KeychainParams, build_keychain

_THIS_DIR = Path(__file__).resolve().parent
_WEB_DIST = _THIS_DIR.parent.parent / "web" / "dist"


def create_app() -> Flask:
    """Application factory."""
    if _WEB_DIST.is_dir():
        app = Flask(__name__, static_folder=str(_WEB_DIST), static_url_path="")
    else:
        app = Flask(__name__)

    _register_routes(app)
    return app


def _register_routes(app: Flask) -> None:
    @app.route("/api/fonts", methods=["GET"])
    def list_fonts():
        return jsonify(available_fonts())

    @app.route("/api/fonts/<name>.ttf", methods=["GET"])
    def serve_font(name: str):
        return send_from_directory(str(FONTS_DIR), f"{name}.ttf")

    @app.route("/api/generate", methods=["POST"])
    def generate():
        data = request.get_json(force=True)
        text = data.get("text", "").strip()
        if not text:
            return jsonify({"error": "text is required"}), 400

        fmt = data.get("format", "3mf").lower()
        if fmt not in ("3mf", "stl"):
            return jsonify({"error": f"unsupported format: {fmt}"}), 400

        param_fields = {f.name for f in dataclasses.fields(KeychainParams)} - {"text"}
        kwargs = {k: v for k, v in data.items() if k in param_fields and v is not None}

        try:
            params = KeychainParams(text=text, **kwargs)
            result = build_keychain(params)
            file_bytes = export_keychain_bytes(result, fmt=fmt)
        except Exception as e:
            return jsonify({"error": str(e)}), 500

        mimetype = (
            "application/vnd.ms-package.3dmanufacturing-3dmodel+xml"
            if fmt == "3mf"
            else "application/sla"
        )
        return send_file(
            io.BytesIO(file_bytes),
            mimetype=mimetype,
            as_attachment=True,
            download_name=f"keychain.{fmt}",
        )

    # SPA catch-all: serve web/dist/ in production
    @app.route("/", defaults={"path": ""})
    @app.route("/<path:path>")
    def serve_spa(path: str):
        if not _WEB_DIST.is_dir():
            return jsonify({"error": "Web UI not built. Run: cd web && npm run build"}), 404
        file_path = _WEB_DIST / path
        if file_path.is_file():
            return send_from_directory(str(_WEB_DIST), path)
        return send_from_directory(str(_WEB_DIST), "index.html")
