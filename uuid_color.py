"""
Minecraft Java Edition (26.2 audited) Locator Bar UUID-to-color reference implementation.
Zero dependencies. MIT License.

Interactive tools & full version boundaries:
- Algorithm guide: https://locatorbarminecraft.com/uuid-color
- Color Finder:    https://locatorbarminecraft.com/colors
- Color Checker:   https://locatorbarminecraft.com/colors/compare
- Neighbor Finder: https://locatorbarminecraft.com/neighbor-finder
"""

import math
import re
import struct
from dataclasses import dataclass

UUID_RE = re.compile(
    r"^[0-9a-f]{8}-?[0-9a-f]{4}-?[0-9a-f]{4}-?[0-9a-f]{4}-?[0-9a-f]{12}$", re.IGNORECASE
)


def f32(value: float) -> float:
    return struct.unpack("<f", struct.pack("<f", float(value)))[0]


def java_round_f32(value: float) -> int:
    # Matches JS Math.round / Java Math.round for non-negative float32 color channels
    return int(math.floor(f32(value) + 0.5))


@dataclass(frozen=True)
class LocatorColor:
    uuid: str
    hash_code: int
    raw_hex: str
    in_game_hex: str
    command: str


def normalize_uuid(raw: str) -> str:
    trimmed = raw.strip()
    if not UUID_RE.match(trimmed):
        raise ValueError(f"Invalid Minecraft UUID: {raw}")
    clean = trimmed.replace("-", "").lower()
    return f"{clean[0:8]}-{clean[8:12]}-{clean[12:16]}-{clean[16:20]}-{clean[20:32]}"


def java_uuid_hash_code(uuid_str: str) -> int:
    clean = normalize_uuid(uuid_str).replace("-", "")
    value = int(clean, 16)
    mask64 = 0xFFFFFFFFFFFFFFFF
    mask32 = 0xFFFFFFFF
    msb = (value >> 64) & mask64
    lsb = value & mask64
    folded = (msb >> 32) ^ msb ^ (lsb >> 32) ^ lsb
    u32 = folded & mask32
    return u32 - 0x100000000 if u32 > 0x7FFFFFFF else u32


def set_brightness_f32(r: int, g: int, b: int, brightness: float = 0.9) -> tuple[int, int, int]:
    mx = max(r, g, b)
    mn = min(r, g, b)
    rng = f32(mx - mn)
    sat = 0.0 if mx == 0 else f32(rng / f32(mx))
    hue = 0.0

    if sat != 0.0:
        cr = f32(f32(mx - r) / rng)
        cg = f32(f32(mx - g) / rng)
        cb = f32(f32(mx - b) / rng)
        if r == mx:
            hue = f32(cb - cg)
        elif g == mx:
            hue = f32(f32(2.0 + cr) - cb)
        else:
            hue = f32(f32(4.0 + cg) - cr)
        hue = f32(hue / 6.0)
        if hue < 0.0:
            hue = f32(hue + 1.0)

    val = f32(brightness)
    if sat == 0.0:
        ch = java_round_f32(f32(val * 255.0))
        return (ch, ch, ch)

    seg = f32(f32(hue - math.floor(hue)) * 6.0)
    off = f32(seg - math.floor(seg))
    p = f32(val * f32(1.0 - sat))
    q = f32(val * f32(1.0 - f32(sat * off)))
    t = f32(val * f32(1.0 - f32(sat * f32(1.0 - off))))
    table = (
        (val, t, p),
        (q, val, p),
        (p, val, t),
        (p, q, val),
        (t, p, val),
        (val, p, q),
    )
    idx = int(seg)
    rc, gc, bc = table[idx] if 0 <= idx < 6 else (val, p, q)
    return (
        max(0, min(255, java_round_f32(f32(rc * 255.0)))),
        max(0, min(255, java_round_f32(f32(gc * 255.0)))),
        max(0, min(255, java_round_f32(f32(bc * 255.0)))),
    )


def rgb_to_hex(r: int, g: int, b: int) -> str:
    return f"#{r:02X}{g:02X}{b:02X}"


def locator_color_from_uuid(uuid_str: str) -> LocatorColor:
    norm = normalize_uuid(uuid_str)
    h = java_uuid_hash_code(norm)
    raw_rgb = ((h >> 16) & 255, (h >> 8) & 255, h & 255)
    game_rgb = set_brightness_f32(*raw_rgb, brightness=0.9)
    game_hex = rgb_to_hex(*game_rgb)
    return LocatorColor(
        uuid=norm,
        hash_code=h,
        raw_hex=rgb_to_hex(*raw_rgb),
        in_game_hex=game_hex,
        command=f"/waypoint modify @s color hex {game_hex[1:]}",
    )


if __name__ == "__main__":
    vectors = [
        ("Notch", "069a79f4-44e9-4726-a5be-fca90e38aaf5", "#F5688E", "#E66185"),
        ("jeb_", "853c80ef-3c37-49fd-aa49-938b674adae6", "#08807F", "#0EE6E4"),
        ("Dinnerbone", "61699b2e-d327-4a01-9f1e-0ea8c3f06bc6", "#A0B441", "#CCE653"),
        ("MHF_Steve", "c06f8906-4c8a-4911-9c29-ea1dbd1aab82", "#D68188", "#E68A92"),
        ("MHF_Alex", "6ab43178-89fd-4905-97f6-0f67d9d76fd9", "#6818C3", "#7A1CE6"),
    ]
    for name, u, expected_raw, expected_game in vectors:
        res = locator_color_from_uuid(u)
        assert res.raw_hex == expected_raw and res.in_game_hex == expected_game, (
            f"Mismatch for {name}: got {res.raw_hex}/{res.in_game_hex}, "
            f"expected {expected_raw}/{expected_game}"
        )
        print(f"{name:<11} {res.uuid}  raw={res.raw_hex}  inGame={res.in_game_hex}")
    print("All 5 Java 26.2 Locator Bar UUID color test vectors passed.")
