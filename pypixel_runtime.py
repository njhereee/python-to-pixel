"""
PyPixel Studio Runtime
Provides the pixel-art drawing API, full color parsing (Hex, RGB, RGBA,
HSV, HSL, and 140+ named colors), and safe execution harness for Python code.
"""

from __future__ import annotations

import base64
import colorsys
import io
import json
import math
import random
import re
import sys
import traceback
from contextlib import redirect_stdout
from typing import Any

MIN_SIZE = 8
MAX_SIZE = 500

# Comprehensive named colors (CSS/HTML standard 140+ colors + transparent)
NAMED_COLORS: dict[str, tuple[int, int, int, int]] = {
    "transparent": (0, 0, 0, 0),
    "none": (0, 0, 0, 0),
    "aliceblue": (240, 248, 255, 255),
    "antiquewhite": (250, 235, 215, 255),
    "aqua": (0, 255, 255, 255),
    "aquamarine": (127, 255, 212, 255),
    "azure": (240, 255, 255, 255),
    "beige": (245, 245, 220, 255),
    "bisque": (255, 228, 196, 255),
    "black": (0, 0, 0, 255),
    "blanchedalmond": (255, 235, 205, 255),
    "blue": (0, 0, 255, 255),
    "blueviolet": (138, 43, 226, 255),
    "brown": (165, 42, 42, 255),
    "burlywood": (222, 184, 135, 255),
    "cadetblue": (95, 158, 160, 255),
    "chartreuse": (127, 255, 0, 255),
    "chocolate": (210, 105, 30, 255),
    "coral": (255, 127, 80, 255),
    "cornflowerblue": (100, 149, 237, 255),
    "cornsilk": (255, 248, 220, 255),
    "crimson": (220, 20, 60, 255),
    "cyan": (0, 255, 255, 255),
    "darkblue": (0, 0, 139, 255),
    "darkcyan": (0, 139, 139, 255),
    "darkgoldenrod": (184, 134, 11, 255),
    "darkgray": (169, 169, 169, 255),
    "darkgrey": (169, 169, 169, 255),
    "darkgreen": (0, 100, 0, 255),
    "darkkhaki": (189, 183, 107, 255),
    "darkmagenta": (139, 0, 139, 255),
    "darkolivegreen": (85, 107, 47, 255),
    "darkorange": (255, 140, 0, 255),
    "darkorchid": (153, 50, 204, 255),
    "darkred": (139, 0, 0, 255),
    "darksalmon": (233, 150, 122, 255),
    "darkseagreen": (143, 188, 143, 255),
    "darkslateblue": (72, 61, 139, 255),
    "darkslategray": (47, 79, 79, 255),
    "darkslategrey": (47, 79, 79, 255),
    "darkturquoise": (0, 206, 209, 255),
    "darkviolet": (148, 0, 211, 255),
    "deeppink": (255, 20, 147, 255),
    "deepskyblue": (0, 191, 255, 255),
    "dimgray": (105, 105, 105, 255),
    "dimgrey": (105, 105, 105, 255),
    "dodgerblue": (30, 144, 255, 255),
    "firebrick": (178, 34, 34, 255),
    "floralwhite": (255, 250, 240, 255),
    "forestgreen": (34, 139, 34, 255),
    "fuchsia": (255, 0, 255, 255),
    "gainsboro": (220, 220, 220, 255),
    "ghostwhite": (248, 248, 255, 255),
    "gold": (255, 215, 0, 255),
    "goldenrod": (218, 165, 32, 255),
    "gray": (128, 128, 128, 255),
    "grey": (128, 128, 128, 255),
    "green": (0, 128, 0, 255),
    "greenyellow": (173, 255, 47, 255),
    "honeydew": (240, 255, 240, 255),
    "hotpink": (255, 105, 180, 255),
    "indianred": (205, 92, 92, 255),
    "indigo": (75, 0, 130, 255),
    "ivory": (255, 255, 240, 255),
    "khaki": (240, 230, 140, 255),
    "lavender": (230, 230, 250, 255),
    "lavenderblush": (255, 240, 245, 255),
    "lawngreen": (124, 252, 0, 255),
    "lemonchiffon": (255, 250, 205, 255),
    "lightblue": (173, 216, 230, 255),
    "lightcoral": (240, 128, 128, 255),
    "lightcyan": (224, 255, 255, 255),
    "lightgoldenrodyellow": (250, 250, 210, 255),
    "lightgray": (211, 211, 211, 255),
    "lightgrey": (211, 211, 211, 255),
    "lightgreen": (144, 238, 144, 255),
    "lightpink": (255, 182, 193, 255),
    "lightsalmon": (255, 160, 122, 255),
    "lightseagreen": (32, 178, 170, 255),
    "lightskyblue": (135, 206, 250, 255),
    "lightslategray": (119, 136, 153, 255),
    "lightslategrey": (119, 136, 153, 255),
    "lightsteelblue": (176, 196, 222, 255),
    "lightyellow": (255, 255, 224, 255),
    "lime": (0, 255, 0, 255),
    "limegreen": (50, 205, 50, 255),
    "linen": (250, 240, 230, 255),
    "magenta": (255, 0, 255, 255),
    "maroon": (128, 0, 0, 255),
    "mediumaquamarine": (102, 205, 170, 255),
    "mediumblue": (0, 0, 205, 255),
    "mediumorchid": (186, 85, 211, 255),
    "mediumpurple": (147, 112, 219, 255),
    "mediumseagreen": (60, 179, 113, 255),
    "mediumslateblue": (123, 104, 238, 255),
    "mediumspringgreen": (0, 250, 154, 255),
    "mediumturquoise": (72, 209, 204, 255),
    "mediumvioletred": (199, 21, 133, 255),
    "midnightblue": (25, 25, 112, 255),
    "mintcream": (245, 255, 250, 255),
    "mistyrose": (255, 228, 225, 255),
    "moccasin": (255, 228, 181, 255),
    "navajowhite": (255, 222, 173, 255),
    "navy": (0, 0, 128, 255),
    "oldlace": (253, 245, 230, 255),
    "olive": (128, 128, 0, 255),
    "olivedrab": (107, 142, 35, 255),
    "orange": (255, 165, 0, 255),
    "orangered": (255, 69, 0, 255),
    "orchid": (218, 112, 214, 255),
    "palegoldenrod": (238, 232, 170, 255),
    "palegreen": (152, 251, 152, 255),
    "paleturquoise": (175, 238, 238, 255),
    "palevioletred": (219, 112, 147, 255),
    "papayawhip": (255, 239, 213, 255),
    "peachpuff": (255, 218, 185, 255),
    "peru": (205, 133, 63, 255),
    "pink": (255, 192, 203, 255),
    "plum": (221, 160, 221, 255),
    "powderblue": (176, 224, 230, 255),
    "purple": (128, 0, 128, 255),
    "rebeccapurple": (102, 51, 153, 255),
    "red": (255, 0, 0, 255),
    "rosybrown": (188, 143, 143, 255),
    "royalblue": (65, 105, 225, 255),
    "saddlebrown": (139, 69, 19, 255),
    "salmon": (250, 128, 114, 255),
    "sandybrown": (244, 164, 96, 255),
    "seagreen": (46, 139, 87, 255),
    "seashell": (255, 245, 238, 255),
    "sienna": (160, 82, 45, 255),
    "silver": (192, 192, 192, 255),
    "skyblue": (135, 206, 235, 255),
    "slateblue": (106, 90, 205, 255),
    "slategray": (112, 128, 144, 255),
    "slategrey": (112, 128, 144, 255),
    "snow": (255, 250, 250, 255),
    "springgreen": (0, 255, 127, 255),
    "steelblue": (70, 130, 180, 255),
    "tan": (210, 180, 140, 255),
    "teal": (0, 128, 128, 255),
    "thistle": (216, 191, 216, 255),
    "tomato": (255, 99, 71, 255),
    "turquoise": (64, 224, 208, 255),
    "violet": (238, 130, 238, 255),
    "wheat": (245, 222, 179, 255),
    "white": (255, 255, 255, 255),
    "whitesmoke": (245, 245, 245, 255),
    "yellow": (255, 255, 0, 255),
    "yellowgreen": (154, 205, 50, 255),
}

_HEX_RE = re.compile(r"^#([0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")


def _clamp_byte(v: float | int) -> int:
    iv = int(round(v))
    if iv < 0:
        return 0
    if iv > 255:
        return 255
    return iv


def parse_color(color: Any) -> tuple[int, int, int, int]:
    """Parse hex, RGB/RGBA tuples, integer 0xRRGGBB, or named CSS colors to (R, G, B, A)."""
    if color is None:
        return (0, 0, 0, 0)

    if isinstance(color, (tuple, list)):
        if len(color) == 3:
            r, g, b = color
            return (_clamp_byte(r), _clamp_byte(g), _clamp_byte(b), 255)
        if len(color) == 4:
            r, g, b, a = color
            # Support float alpha 0.0..1.0 if strictly between 0 and 1
            if isinstance(a, float) and 0.0 <= a <= 1.0:
                a_byte = _clamp_byte(a * 255)
            else:
                a_byte = _clamp_byte(a)
            return (_clamp_byte(r), _clamp_byte(g), _clamp_byte(b), a_byte)
        raise ValueError(f"Tuple warna harus berisi 3 (RGB) atau 4 (RGBA) nilai, bukan {len(color)}.")

    if isinstance(color, int):
        if color < 0:
            raise ValueError(f"Nilai warna integer tidak boleh negatif: {color}")
        if color <= 0xFFFFFF:
            return ((color >> 16) & 0xFF, (color >> 8) & 0xFF, color & 0xFF, 255)
        return (
            (color >> 24) & 0xFF,
            (color >> 16) & 0xFF,
            (color >> 8) & 0xFF,
            color & 0xFF,
        )

    if isinstance(color, str):
        s = color.strip().lower()
        if not s:
            return (0, 0, 0, 0)
        if s in NAMED_COLORS:
            return NAMED_COLORS[s]
        match = _HEX_RE.match(s)
        if match:
            hx = match.group(1)
            if len(hx) == 3:
                return tuple(int(c * 2, 16) for c in hx) + (255,)  # type: ignore[return-value]
            if len(hx) == 4:
                return tuple(int(c * 2, 16) for c in hx)  # type: ignore[return-value]
            if len(hx) == 6:
                return (int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16), 255)
            if len(hx) == 8:
                return (int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16), int(hx[6:8], 16))
        raise ValueError(f"Format warna tidak dikenal: '{color}'")

    raise ValueError(f"Tipe warna tidak didukung: {type(color).__name__}")


def rgb(r: float, g: float, b: float) -> tuple[int, int, int, int]:
    """Create an opaque RGBA color tuple from 0..255 R, G, B values."""
    return (_clamp_byte(r), _clamp_byte(g), _clamp_byte(b), 255)


def rgba(r: float, g: float, b: float, a: float = 255) -> tuple[int, int, int, int]:
    """Create an RGBA color tuple. Alpha accepts 0..255 (or float 0.0..1.0)."""
    if isinstance(a, float) and 0.0 <= a <= 1.0:
        a_val = _clamp_byte(a * 255)
    else:
        a_val = _clamp_byte(a)
    return (_clamp_byte(r), _clamp_byte(g), _clamp_byte(b), a_val)


def hsv(h: float, s: float = 1.0, v: float = 1.0, a: int = 255) -> tuple[int, int, int, int]:
    """Convert HSV (h in 0..360 or 0..1, s/v in 0..1) to RGBA tuple."""
    hue = (h / 360.0) if h > 1.0 else h
    hue = hue % 1.0
    sat = max(0.0, min(1.0, float(s)))
    val = max(0.0, min(1.0, float(v)))
    r, g, b = colorsys.hsv_to_rgb(hue, sat, val)
    return (_clamp_byte(r * 255), _clamp_byte(g * 255), _clamp_byte(b * 255), _clamp_byte(a))


def hsl(h: float, s: float = 1.0, l: float = 0.5, a: int = 255) -> tuple[int, int, int, int]:
    """Convert HSL (h in 0..360 or 0..1, s/l in 0..1) to RGBA tuple."""
    hue = (h / 360.0) if h > 1.0 else h
    hue = hue % 1.0
    sat = max(0.0, min(1.0, float(s)))
    light = max(0.0, min(1.0, float(l)))
    r, g, b = colorsys.hls_to_rgb(hue, light, sat)
    return (_clamp_byte(r * 255), _clamp_byte(g * 255), _clamp_byte(b * 255), _clamp_byte(a))


def lerp_color(c1: Any, c2: Any, t: float) -> tuple[int, int, int, int]:
    """Linearly interpolate between two colors (t in 0.0..1.0)."""
    r1, g1, b1, a1 = parse_color(c1)
    r2, g2, b2, a2 = parse_color(c2)
    t_clamped = max(0.0, min(1.0, float(t)))
    return (
        _clamp_byte(r1 + (r2 - r1) * t_clamped),
        _clamp_byte(g1 + (g2 - g1) * t_clamped),
        _clamp_byte(b1 + (b2 - b1) * t_clamped),
        _clamp_byte(a1 + (a2 - a1) * t_clamped),
    )


class _CanvasRow:
    """Row proxy enabling direct `canvas[y][x] = color` assignment."""

    def __init__(self, buffer: bytearray, width: int, y: int) -> None:
        self._buffer = buffer
        self._width = width
        self._y = y

    def __getitem__(self, x: int) -> tuple[int, int, int, int]:
        if not (0 <= x < self._width):
            raise IndexError(f"Koordinat X={x} di luar batas 0..{self._width - 1}")
        idx = (self._y * self._width + x) * 4
        return (
            self._buffer[idx],
            self._buffer[idx + 1],
            self._buffer[idx + 2],
            self._buffer[idx + 3],
        )

    def __setitem__(self, x: int, color: Any) -> None:
        if not (0 <= x < self._width):
            return
        r, g, b, a = parse_color(color)
        idx = (self._y * self._width + x) * 4
        self._buffer[idx] = r
        self._buffer[idx + 1] = g
        self._buffer[idx + 2] = b
        self._buffer[idx + 3] = a

    def __len__(self) -> int:
        return self._width


class PixelCanvas:
    """2D RGBA pixel canvas supporting direct indexing and drawing primitives."""

    def __init__(self, width: int, height: int) -> None:
        self.width = width
        self.height = height
        self.buffer = bytearray(width * height * 4)

    def __getitem__(self, y: int) -> _CanvasRow:
        if not (0 <= y < self.height):
            raise IndexError(f"Koordinat Y={y} di luar batas 0..{self.height - 1}")
        return _CanvasRow(self.buffer, self.width, y)

    def __len__(self) -> int:
        return self.height

    def set_pixel(self, x: int, y: int, color: Any) -> None:
        ix = int(x)
        iy = int(y)
        if 0 <= ix < self.width and 0 <= iy < self.height:
            r, g, b, a = parse_color(color)
            idx = (iy * self.width + ix) * 4
            self.buffer[idx] = r
            self.buffer[idx + 1] = g
            self.buffer[idx + 2] = b
            self.buffer[idx + 3] = a

    def get_pixel(self, x: int, y: int) -> tuple[int, int, int, int]:
        ix = int(x)
        iy = int(y)
        if 0 <= ix < self.width and 0 <= iy < self.height:
            idx = (iy * self.width + ix) * 4
            return (
                self.buffer[idx],
                self.buffer[idx + 1],
                self.buffer[idx + 2],
                self.buffer[idx + 3],
            )
        return (0, 0, 0, 0)

    def fill(self, color: Any) -> None:
        r, g, b, a = parse_color(color)
        pixel = bytes((r, g, b, a))
        self.buffer[:] = pixel * (self.width * self.height)

    def clear(self) -> None:
        self.buffer[:] = b"\x00" * (self.width * self.height * 4)

    def draw_rect(
        self, x: int, y: int, w: int, h: int, color: Any, filled: bool = True
    ) -> None:
        rgba_val = parse_color(color)
        x0, y0 = int(x), int(y)
        x1, y1 = x0 + int(w), y0 + int(h)
        if filled:
            cx0 = max(0, x0)
            cy0 = max(0, y0)
            cx1 = min(self.width, x1)
            cy1 = min(self.height, y1)
            for py in range(cy0, cy1):
                for px in range(cx0, cx1):
                    idx = (py * self.width + px) * 4
                    self.buffer[idx : idx + 4] = bytes(rgba_val)
        else:
            for px in range(x0, x1):
                self.set_pixel(px, y0, rgba_val)
                self.set_pixel(px, y1 - 1, rgba_val)
            for py in range(y0, y1):
                self.set_pixel(x0, py, rgba_val)
                self.set_pixel(x1 - 1, py, rgba_val)

    def draw_line(self, x0: int, y0: int, x1: int, y1: int, color: Any) -> None:
        rgba_val = parse_color(color)
        x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set_pixel(x0, y0, rgba_val)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def draw_circle(
        self, cx: int, cy: int, radius: int, color: Any, filled: bool = True
    ) -> None:
        rgba_val = parse_color(color)
        cx, cy, r = int(cx), int(cy), int(radius)
        if r < 0:
            return
        if filled:
            r_sq = r * r
            for dy in range(-r, r + 1):
                for dx in range(-r, r + 1):
                    if dx * dx + dy * dy <= r_sq:
                        self.set_pixel(cx + dx, cy + dy, rgba_val)
        else:
            x = r
            y = 0
            err = 1 - x
            while x >= y:
                for px, py in (
                    (cx + x, cy + y),
                    (cx + y, cy + x),
                    (cx - y, cy + x),
                    (cx - x, cy + y),
                    (cx - x, cy - y),
                    (cx - y, cy - x),
                    (cx + y, cy - x),
                    (cx + x, cy - y),
                ):
                    self.set_pixel(px, py, rgba_val)
                y += 1
                if err < 0:
                    err += 2 * y + 1
                else:
                    x -= 1
                    err += 2 * (y - x) + 1

    def draw_sprite(
        self,
        pattern: list[str] | str,
        palette: dict[str, Any],
        x: int = 0,
        y: int = 0,
        scale: int = 1,
    ) -> None:
        """Draw an ASCII sprite grid using a character->color palette mapping."""
        rows = pattern.strip("\n").splitlines() if isinstance(pattern, str) else pattern
        parsed_pal = {k: parse_color(v) for k, v in palette.items()}
        sc = max(1, int(scale))
        for ry, row in enumerate(rows):
            for rx, ch in enumerate(row):
                if ch in parsed_pal:
                    c = parsed_pal[ch]
                    if sc == 1:
                        self.set_pixel(x + rx, y + ry, c)
                    else:
                        self.draw_rect(x + rx * sc, y + ry * sc, sc, sc, c, filled=True)


def validate_dimensions(width: int, height: int) -> tuple[int, int]:
    w = int(width)
    h = int(height)
    if not (MIN_SIZE <= w <= MAX_SIZE):
        raise ValueError(f"Lebar harus antara {MIN_SIZE} dan {MAX_SIZE} (diterima {w}).")
    if not (MIN_SIZE <= h <= MAX_SIZE):
        raise ValueError(f"Tinggi harus antara {MIN_SIZE} dan {MAX_SIZE} (diterima {h}).")
    return w, h


def execute_pixel_code(code: str, width: int, height: int) -> dict[str, Any]:
    """Execute user Python pixel-art code and return compressed RGBA payload."""
    w, h = validate_dimensions(width, height)
    pc = PixelCanvas(w, h)

    env: dict[str, Any] = {
        "__builtins__": __builtins__,
        "WIDTH": w,
        "HEIGHT": h,
        "width": w,
        "height": h,
        "canvas": pc,
        "grid": pc,
        "set_pixel": pc.set_pixel,
        "get_pixel": pc.get_pixel,
        "fill": pc.fill,
        "clear": pc.clear,
        "draw_rect": pc.draw_rect,
        "draw_line": pc.draw_line,
        "draw_circle": pc.draw_circle,
        "draw_sprite": pc.draw_sprite,
        "rgb": rgb,
        "rgba": rgba,
        "hsv": hsv,
        "hsl": hsl,
        "lerp_color": lerp_color,
        "COLORS": NAMED_COLORS,
        "math": math,
        "random": random,
        "colorsys": colorsys,
    }

    stdout_buf = io.StringIO()
    try:
        compiled = compile(code, "<pixel_code.py>", "exec")
        with redirect_stdout(stdout_buf):
            exec(compiled, env, env)

        # Support optional `pixels` 2D list if user assigned one directly
        if "pixels" in env and isinstance(env["pixels"], list):
            pix_rows = env["pixels"]
            for py, row in enumerate(pix_rows[:h]):
                if isinstance(row, (list, tuple)):
                    for px, val in enumerate(row[:w]):
                        if val is not None:
                            pc.set_pixel(px, py, val)

    except Exception as exc:
        tb_lines = traceback.format_exception(type(exc), exc, exc.__traceback__)
        # Trim internal runner frames so user sees their code line clearly
        user_tb = [ln for ln in tb_lines if "pypixel_runtime.py" not in ln]
        return {
            "ok": False,
            "error": "".join(user_tb).strip() or f"{type(exc).__name__}: {exc}",
            "stdout": stdout_buf.getvalue()[:4000],
        }

    # Count non-transparent pixels
    buf = pc.buffer
    filled_count = sum(1 for i in range(3, len(buf), 4) if buf[i] > 0)
    return {
        "ok": True,
        "width": w,
        "height": h,
        "rgba_b64": base64.b64encode(bytes(buf)).decode("ascii"),
        "filled_pixels": filled_count,
        "total_pixels": w * h,
        "stdout": stdout_buf.getvalue()[:4000],
    }


def _main_cli() -> None:
    """Subprocess entrypoint reading JSON payload from stdin."""
    raw = sys.stdin.read()
    req = json.loads(raw)
    result = execute_pixel_code(
        code=req.get("code", ""),
        width=int(req.get("width", 16)),
        height=int(req.get("height", 16)),
    )
    sys.stdout.write(json.dumps(result))


if __name__ == "__main__":
    _main_cli()
