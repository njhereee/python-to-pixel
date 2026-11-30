"""Automated tests for PyPixel Studio runtime, PNG encoder, and HTTP API."""

from __future__ import annotations

import base64
import json
import struct
import sys
import threading
import unittest
import urllib.request
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from http.server import ThreadingHTTPServer
from png_encoder import encode_rgba_to_png
from pypixel_runtime import execute_pixel_code, parse_color, validate_dimensions
from server import PyPixelHandler


def read_png_dimensions(png_bytes: bytes) -> tuple[int, int]:
    assert png_bytes[:8] == b"\x89PNG\r\n\x1a\n", "Invalid PNG signature"
    ihdr_len, chunk_type = struct.unpack(">I4s", png_bytes[8:16])
    assert chunk_type == b"IHDR" and ihdr_len == 13
    width, height = struct.unpack(">II", png_bytes[16:24])
    return width, height


class TestPyPixelStudio(unittest.TestCase):
    def test_dimension_validation(self) -> None:
        self.assertEqual(validate_dimensions(8, 8), (8, 8))
        self.assertEqual(validate_dimensions(50, 100), (50, 100))
        self.assertEqual(validate_dimensions(500, 500), (500, 500))
        with self.assertRaises(ValueError):
            validate_dimensions(7, 16)
        with self.assertRaises(ValueError):
            validate_dimensions(16, 501)

    def test_full_color_formats(self) -> None:
        self.assertEqual(parse_color("#ff0055"), (255, 0, 85, 255))
        self.assertEqual(parse_color("#f05"), (255, 0, 85, 255))
        self.assertEqual(parse_color("#11223344"), (0x11, 0x22, 0x33, 0x44))
        self.assertEqual(parse_color((12, 34, 56)), (12, 34, 56, 255))
        self.assertEqual(parse_color((12, 34, 56, 128)), (12, 34, 56, 128))
        self.assertEqual(parse_color("crimson"), (220, 20, 60, 255))
        self.assertEqual(parse_color("transparent"), (0, 0, 0, 0))

    def test_arbitrary_size_and_png_export(self) -> None:
        code = """
fill("#102030")
set_pixel(0, 0, "#ff0000")
canvas[99][49] = rgb(0, 255, 128)
draw_rect(10, 10, 20, 30, hsv(200, 0.8, 0.9))
print("ok-50x100")
"""
        res = execute_pixel_code(code, 50, 100)
        self.assertTrue(res["ok"], res.get("error"))
        self.assertEqual(res["width"], 50)
        self.assertEqual(res["height"], 100)
        self.assertEqual(res["total_pixels"], 5000)
        self.assertEqual(res["filled_pixels"], 5000)
        self.assertIn("ok-50x100", res["stdout"])

        raw_rgba = base64.b64decode(res["rgba_b64"])
        self.assertEqual(raw_rgba[0:4], bytes((255, 0, 0, 255)))
        last_idx = (99 * 50 + 49) * 4
        self.assertEqual(raw_rgba[last_idx : last_idx + 4], bytes((0, 255, 128, 255)))

        png_1x = encode_rgba_to_png(raw_rgba, 50, 100, scale=1)
        self.assertEqual(read_png_dimensions(png_1x), (50, 100))

        png_4x = encode_rgba_to_png(raw_rgba, 50, 100, scale=4)
        self.assertEqual(read_png_dimensions(png_4x), (200, 400))

    def test_max_500x500_performance_and_png(self) -> None:
        code = """
fill("#123456")
draw_circle(250, 250, 100, "#ffaa00")
"""
        res = execute_pixel_code(code, 500, 500)
        self.assertTrue(res["ok"], res.get("error"))
        raw_rgba = base64.b64decode(res["rgba_b64"])
        png_1x = encode_rgba_to_png(raw_rgba, 500, 500, scale=1)
        self.assertEqual(read_png_dimensions(png_1x), (500, 500))

    def test_http_api_run_and_export_png(self) -> None:
        server = ThreadingHTTPServer(("127.0.0.1", 0), PyPixelHandler)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            # 1. GET /
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/") as resp:
                html = resp.read().decode("utf-8")
                self.assertEqual(resp.status, 200)
                self.assertIn("PyPixel Studio", html)

            # 2. POST /api/run (50x100)
            run_req = urllib.request.Request(
                f"http://127.0.0.1:{port}/api/run",
                data=json.dumps(
                    {
                        "code": 'fill("#224466")\nset_pixel(5, 10, "#ff00aa")',
                        "width": 50,
                        "height": 100,
                    }
                ).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(run_req) as resp:
                run_data = json.loads(resp.read().decode("utf-8"))
                self.assertTrue(run_data["ok"])
                self.assertEqual(run_data["width"], 50)
                self.assertEqual(run_data["height"], 100)

            # 3. POST /api/export-png (8x scaled -> 400x800 PNG)
            png_req = urllib.request.Request(
                f"http://127.0.0.1:{port}/api/export-png",
                data=json.dumps(
                    {
                        "width": 50,
                        "height": 100,
                        "rgba_b64": run_data["rgba_b64"],
                        "scale": 8,
                        "filename": "uji-50x100.png",
                    }
                ).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(png_req) as resp:
                self.assertEqual(resp.status, 200)
                self.assertEqual(resp.headers.get("Content-Type"), "image/png")
                png_bytes = resp.read()
                self.assertEqual(read_png_dimensions(png_bytes), (400, 800))
        finally:
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
