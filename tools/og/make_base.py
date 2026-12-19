"""Write the solid-colour PNGs used to build the social card images.

assets/og/base.png      1200x630 card background (#0E2731)
assets/og/bar-<t>.png   12x630 bar for the left edge, one per topic, plus
                        bar-site.png for pages without a topic

Hugo draws the title on top at build time (layouts/partials/seo/og-image.html).
Standard library only. Run from the repo root:

    tools/migrate/.venv/bin/python tools/og/make_base.py
"""

from __future__ import annotations

import struct
import sys
import zlib
from pathlib import Path

OUT_DIR = Path("assets/og")
CARD_SIZE = (1200, 630)
BAR_WIDTH = 12
BASE_COLOUR = "#0E2731"
# Chip colours (Global Constraints); the site card uses the accent red.
BAR_COLOURS = {
    "linux": "#F2A541",
    "programming": "#3BB4C1",
    "ai": "#E86A92",
    "site": "#E5322D",
}


def hex_to_rgb(colour: str) -> tuple[int, int, int]:
    value = colour.lstrip("#")
    if len(value) != 6:
        raise ValueError(f"expected #RRGGBB, got {colour!r}")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def _chunk(kind: bytes, data: bytes) -> bytes:
    body = kind + data
    return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)


def solid_png(width: int, height: int, colour: str) -> bytes:
    """Return an 8-bit RGB PNG filled with one colour."""
    if width <= 0 or height <= 0:
        raise ValueError("width and height must be positive")
    row = b"\x00" + bytes(hex_to_rgb(colour)) * width  # filter type 0 + pixels
    raw = row * height
    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + _chunk(b"IHDR", header)
        + _chunk(b"IDAT", zlib.compress(raw, 9))
        + _chunk(b"IEND", b"")
    )


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    width, height = CARD_SIZE
    targets = {"base.png": solid_png(width, height, BASE_COLOUR)}
    for name, colour in BAR_COLOURS.items():
        targets[f"bar-{name}.png"] = solid_png(BAR_WIDTH, height, colour)
    for filename, data in targets.items():
        path = OUT_DIR / filename
        path.write_bytes(data)
        print(f"wrote {path} ({len(data)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
