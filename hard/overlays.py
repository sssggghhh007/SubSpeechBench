"""Portable, font-free background graphics for the Hard video filter chain."""

from functools import lru_cache
from random import Random


# Original 5-by-7 pixels. A slash starts the next row.
_FONT = {
    "0": "01110/10001/10001/10001/10001/10001/01110",
    "2": "01110/10001/00001/00010/00100/01000/11111",
    "3": "11110/00001/00001/01110/00001/00001/11110",
    "4": "00010/00110/01010/10010/11111/00010/00010",
    "7": "11111/00001/00010/00100/01000/01000/01000",
    "9": "01110/10001/10001/01111/00001/00001/01110",
    "E": "11111/10000/10000/11110/10000/10000/11111",
    "I": "11111/00100/00100/00100/00100/00100/11111",
    "L": "10000/10000/10000/10000/10000/10000/11111",
    "N": "10001/11001/11001/10101/10011/10011/10001",
    "P": "11110/10001/10001/11110/10000/10000/10000",
    "S": "01111/10000/10000/01110/00001/00001/11110",
    "T": "11111/00100/00100/00100/00100/00100/00100",
    "V": "10001/10001/10001/10001/10001/01010/00100",
    "W": "10001/10001/10001/10101/10101/11011/10001",
}

_Rectangle = tuple[int, int, int, int]


def _scan_runs(rows: tuple[str, ...]) -> tuple[_Rectangle, ...]:
    """Merge runs that repeat on consecutive rows without double-painting."""
    out = []
    active: dict[tuple[int, int], int] = {}
    for y, row in enumerate((*rows, "")):
        runs = {}
        x = 0
        while x < len(row):
            start = x
            while x < len(row) and row[x] == "1":
                x += 1
            if x > start:
                span = (start, x - start)
                runs[span] = active.pop(span, y)
            x += 1
        out.extend((left, top, size, y - top) for (left, size), top in active.items())
        active = runs
    return tuple(out)


@lru_cache(maxsize=None)
def _glyph(char: str) -> tuple[_Rectangle, ...]:
    rows = tuple(_FONT[char].split("/"))
    horizontal = _scan_runs(rows)
    columns = tuple("".join(column) for column in zip(*rows))
    vertical = tuple((y, x, h, w) for x, y, w, h in _scan_runs(columns))
    return min((horizontal, vertical), key=len)


def filters(width: int, height: int, seed: int) -> list[str]:
    """Return comma-joinable FFmpeg drawboxes for the given yuv420p raster.

    Timeline gates use existing frame timestamps and repeat every 180 seconds.
    All ink and backing stay within the top fifth, including 4:2:0 chroma.
    """
    if width < 128 or height < 72:
        return []

    top_limit = (height // 5) & ~1
    cell = max(1, min((height + 80) // 210, width // 70, top_limit // 12))
    margin = max(3, cell * 2)
    rng = Random(seed)
    station = "2479"[int(rng.random() * 4)]
    side_offset = int(rng.random() * 3) * cell
    accent = ("0x88c8d8", "0xe2b47a", "0x9fcbb0")[int(rng.random() * 3)]
    out: list[str] = []

    def box(rect: _Rectangle, color: str, gate: str) -> None:
        x, y, w, h = rect
        out.append(f"drawbox={x}:{y}:{w}:{h}:{color}:t=fill:enable='{gate}'")

    for phase, label in enumerate((f"TV{station}", "LIVE", "NEWS 03", "P04")):
        gate = f"eq(floor(mod(t,180)/45),{phase})"
        # The live indicator gets an extra cell and a gap to its left.
        inset = (5 if phase == 1 else 2) * cell
        panel_w = (len(label) * 6 - 1) * cell + inset + 2 * cell
        panel_h = 11 * cell
        if phase in (1, 3):
            x = width - margin - panel_w
        else:
            x = margin + side_offset + (width // 28 if phase == 2 else 0)
        y = (margin, margin, height * 11 // 100, height * 15 // 100)[phase]
        x = max(0, min(x, width - panel_w))
        y = max(0, min(y, top_limit - panel_h))

        backing = ("black@0.19", "black@0.32", "0x172631@0.26", "black@0.15")[phase]
        ink = ("white@0.48", "white@0.64", "0xe5f1f1@0.51", "white@0.36")[phase]
        box((x, y, panel_w, panel_h), backing, gate)
        if phase in (0, 2):
            box((x, y, panel_w if phase == 2 else 5 * cell, cell), f"{accent}@0.49", gate)
        elif phase == 1:
            blink = f"{gate}*lt(mod(t,2),1.25)"
            box((x + cell, y + 4 * cell, 2 * cell, 2 * cell), "0xe68977@0.72", blink)

        for index, char in enumerate(label):
            if char == " ":
                continue
            x0 = x + inset + index * 6 * cell
            y0 = y + 2 * cell
            for dx, dy, w, h in _glyph(char):
                box((x0 + dx * cell, y0 + dy * cell, w * cell, h * cell), ink, gate)

    return out
