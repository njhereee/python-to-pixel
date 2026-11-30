"""
Pure-Python RGBA PNG encoder with crisp nearest-neighbor scaling.
Zero external dependencies required.
"""

from __future__ import annotations

import struct
import zlib


def _png_chunk(chunk_type: bytes, data: bytes) -> bytes:
    chunk = chunk_type + data
    crc = zlib.crc32(chunk) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + chunk + struct.pack(">I", crc)


def scale_rgba_nearest(
    rgba_bytes: bytes, width: int, height: int, scale: int
) -> tuple[bytes, int, int]:
    """Scale RGBA buffer by an integer factor using nearest-neighbor."""
    if scale <= 1:
        return rgba_bytes, width, height

    new_w = width * scale
    new_h = height * scale
    out = bytearray(new_w * new_h * 4)
    row_stride = width * 4

    for y in range(height):
        src_row_start = y * row_stride
        scaled_row = bytearray(new_w * 4)
        for x in range(width):
            px_start = src_row_start + x * 4
            pixel = rgba_bytes[px_start : px_start + 4]
            dst_x = x * scale * 4
            scaled_row[dst_x : dst_x + scale * 4] = pixel * scale
        for sy in range(scale):
            dst_y = (y * scale + sy) * new_w * 4
            out[dst_y : dst_y + new_w * 4] = scaled_row

    return bytes(out), new_w, new_h


def encode_rgba_to_png(
    rgba_bytes: bytes, width: int, height: int, scale: int = 1
) -> bytes:
    """Encode raw RGBA bytes into a valid PNG byte stream."""
    expected = width * height * 4
    if len(rgba_bytes) != expected:
        raise ValueError(
            f"Ukuran buffer RGBA tidak sesuai ({len(rgba_bytes)} != {expected})."
        )

    scaled_bytes, out_w, out_h = scale_rgba_nearest(rgba_bytes, width, height, scale)

    # PNG scanlines: filter type 0 (None) before each row
    stride = out_w * 4
    raw_scanlines = bytearray((stride + 1) * out_h)
    for y in range(out_h):
        src_start = y * stride
        dst_start = y * (stride + 1)
        raw_scanlines[dst_start] = 0
        raw_scanlines[dst_start + 1 : dst_start + 1 + stride] = scaled_bytes[
            src_start : src_start + stride
        ]

    ihdr = struct.pack(">IIBBBBB", out_w, out_h, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(raw_scanlines), level=6)

    return b"".join(
        [
            b"\x89PNG\r\n\x1a\n",
            _png_chunk(b"IHDR", ihdr),
            _png_chunk(b"IDAT", idat),
            _png_chunk(b"IEND", b""),
        ]
    )
