"""
PyPixel Studio - Local Web Server
Zero-dependency Python 3 server for running Python pixel-art code and exporting crisp PNGs.
"""

from __future__ import annotations

import base64
import json
import mimetypes
import os
import subprocess
import sys
import time
import webbrowser
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from png_encoder import encode_rgba_to_png
from pypixel_runtime import MAX_SIZE, MIN_SIZE, validate_dimensions

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
RUNTIME_SCRIPT = BASE_DIR / "pypixel_runtime.py"

EXEC_TIMEOUT_SECONDS = 6.0
MAX_EXPORT_DIMENSION = 4000


class PyPixelHandler(BaseHTTPRequestHandler):
    """HTTP handler serving static assets and pixel-art API endpoints."""

    server_version = "PyPixelStudio/1.0"

    def log_message(self, format: str, *args: Any) -> None:
        # Keep console output clean and readable
        sys.stderr.write(f"[PyPixel] {self.address_string()} - {format % args}\n")

    def _send_json(self, status: int, payload: dict[str, Any]) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self, max_bytes: int = 8 * 1024 * 1024) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        if length > max_bytes:
            raise ValueError("Payload terlalu besar.")
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        rel_path = parsed.path.lstrip("/")
        if not rel_path:
            rel_path = "index.html"

        target = (STATIC_DIR / rel_path).resolve()
        if not str(target).startswith(str(STATIC_DIR.resolve())) or not target.is_file():
            self.send_error(404, "File tidak ditemukan")
            return

        mime_type, _ = mimetypes.guess_type(str(target))
        content = target.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", f"{mime_type or 'application/octet-stream'}; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(content)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/run":
            self._handle_run()
        elif parsed.path == "/api/export-png":
            self._handle_export_png()
        else:
            self._send_json(404, {"ok": False, "error": "Endpoint tidak ditemukan."})

    def _handle_run(self) -> None:
        try:
            data = self._read_json_body()
            code = str(data.get("code", ""))
            w, h = validate_dimensions(int(data.get("width", 16)), int(data.get("height", 16)))
        except (ValueError, TypeError, json.JSONDecodeError) as exc:
            self._send_json(400, {"ok": False, "error": str(exc)})
            return

        payload = json.dumps({"code": code, "width": w, "height": h})
        started = time.perf_counter()

        try:
            proc = subprocess.run(
                [sys.executable, str(RUNTIME_SCRIPT)],
                input=payload,
                text=True,
                capture_output=True,
                timeout=EXEC_TIMEOUT_SECONDS,
                cwd=str(BASE_DIR),
            )
        except subprocess.TimeoutExpired:
            self._send_json(
                200,
                {
                    "ok": False,
                    "error": f"Timeout: Kode Python berjalan lebih dari {EXEC_TIMEOUT_SECONDS:.0f} detik (kemungkinan infinite loop).",
                    "stdout": "",
                },
            )
            return

        elapsed_ms = round((time.perf_counter() - started) * 1000, 1)

        if proc.returncode != 0:
            err_msg = proc.stderr.strip() or f"Proses Python keluar dengan kode {proc.returncode}"
            self._send_json(200, {"ok": False, "error": err_msg, "stdout": ""})
            return

        try:
            result = json.loads(proc.stdout)
        except json.JSONDecodeError:
            self._send_json(
                200,
                {
                    "ok": False,
                    "error": "Output runtime tidak valid.",
                    "stdout": proc.stdout[:1000],
                },
            )
            return

        result["elapsed_ms"] = elapsed_ms
        self._send_json(200, result)

    def _handle_export_png(self) -> None:
        try:
            data = self._read_json_body()
            w, h = validate_dimensions(int(data.get("width", 16)), int(data.get("height", 16)))
            scale = max(1, int(data.get("scale", 1)))
            if w * scale > MAX_EXPORT_DIMENSION or h * scale > MAX_EXPORT_DIMENSION:
                max_allowed = max(1, MAX_EXPORT_DIMENSION // max(w, h))
                raise ValueError(
                    f"Hasil PNG ({w * scale}x{h * scale}) melebihi batas {MAX_EXPORT_DIMENSION}px. "
                    f"Untuk ukuran {w}x{h}, skala maksimal adalah {max_allowed}x."
                )

            if "rgba_b64" in data and data["rgba_b64"]:
                raw_rgba = base64.b64decode(str(data["rgba_b64"]))
            else:
                b64_data = str(data.get("rgba_zlib_b64", ""))
                raw_rgba = zlib.decompress(base64.b64decode(b64_data))
            png_bytes = encode_rgba_to_png(raw_rgba, w, h, scale=scale)
            filename = str(data.get("filename") or f"pixel-art-{w}x{h}.png")
            safe_name = "".join(c for c in filename if c.isalnum() or c in "-_.") or "pixel-art.png"
            if not safe_name.lower().endswith(".png"):
                safe_name += ".png"
        except (ValueError, TypeError, zlib.error, json.JSONDecodeError) as exc:
            self._send_json(400, {"ok": False, "error": str(exc)})
            return

        self.send_response(200)
        self.send_header("Content-Type", "image/png")
        self.send_header("Content-Disposition", f'attachment; filename="{safe_name}"')
        self.send_header("Content-Length", str(len(png_bytes)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(png_bytes)


def run_server(host: str = "127.0.0.1", port: int = 8000, open_browser: bool = False) -> None:
    server = ThreadingHTTPServer((host, port), PyPixelHandler)
    url = f"http://{host}:{port}"
    print("=" * 54)
    print("  PyPixel Studio - Python to Pixel Art Website")
    print(f"  Server aktif di : {url}")
    print(f"  Ukuran didukung : {MIN_SIZE}x{MIN_SIZE} s/d {MAX_SIZE}x{MAX_SIZE} piksel")
    print("  Tekan Ctrl+C untuk menghentikan server.")
    print("=" * 54)
    if open_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer dihentikan.")
    finally:
        server.server_close()


if __name__ == "__main__":
    port_env = int(os.environ.get("PORT", "8000"))
    should_open = "--open" in sys.argv
    run_server(port=port_env, open_browser=should_open)
