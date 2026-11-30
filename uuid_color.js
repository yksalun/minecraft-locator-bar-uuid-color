/**
 * Minecraft Java Edition (26.2 audited) Locator Bar UUID-to-color reference implementation.
 * Zero dependencies. MIT License.
 *
 * Interactive tools & full version boundaries:
 * - Algorithm guide: https://locatorbarminecraft.com/uuid-color
 * - Color Finder:    https://locatorbarminecraft.com/colors
 * - Color Checker:   https://locatorbarminecraft.com/colors/compare
 * - Neighbor Finder: https://locatorbarminecraft.com/neighbor-finder
 */

const UUID_RE = /^[0-9a-f]{8}-?[0-9a-f]{4}-?[0-9a-f]{4}-?[0-9a-f]{4}-?[0-9a-f]{12}$/i;
const f32 = Math.fround;

export function normalizeUuid(input) {
  const trimmed = String(input).trim();
  if (!UUID_RE.test(trimmed)) {
    throw new Error(`Invalid Minecraft UUID: ${input}`);
  }
  const clean = trimmed.replace(/-/g, "").toLowerCase();
  return [
    clean.slice(0, 8),
    clean.slice(8, 12),
    clean.slice(12, 16),
    clean.slice(16, 20),
    clean.slice(20),
  ].join("-");
}

export function javaUuidHashCode(uuid) {
  const clean = normalizeUuid(uuid).replace(/-/g, "");
  const value = BigInt(`0x${clean}`);
  const mask64 = 0xffffffffffffffffn;
  const mask32 = 0xffffffffn;
  const msb = (value >> 64n) & mask64;
  const lsb = value & mask64;
  const folded = (msb >> 32n) ^ msb ^ (lsb >> 32n) ^ lsb;
  const unsigned32 = Number(folded & mask32);
  return unsigned32 > 0x7fffffff ? unsigned32 - 0x100000000 : unsigned32;
}

export function setBrightnessFloat32(rgb, brightness = 0.9) {
  const { r, g, b } = rgb;
  const mx = Math.max(r, g, b);
  const mn = Math.min(r, g, b);
  const rng = f32(mx - mn);
  const sat = mx === 0 ? 0 : f32(rng / f32(mx));
  let hue = 0;

  if (sat !== 0) {
    const cr = f32(f32(mx - r) / rng);
    const cg = f32(f32(mx - g) / rng);
    const cb = f32(f32(mx - b) / rng);
    if (r === mx) hue = f32(cb - cg);
    else if (g === mx) hue = f32(f32(2 + cr) - cb);
    else hue = f32(f32(4 + cg) - cr);
    hue = f32(hue / 6);
    if (hue < 0) hue = f32(hue + 1);
  }

  const val = f32(brightness);
  if (sat === 0) {
    const ch = Math.round(f32(val * 255));
    return { r: ch, g: ch, b: ch };
  }

  const seg = f32(f32(hue - Math.floor(hue)) * 6);
  const off = f32(seg - Math.floor(seg));
  const p = f32(val * f32(1 - sat));
  const q = f32(val * f32(1 - f32(sat * off)));
  const t = f32(val * f32(1 - f32(sat * f32(1 - off))));
  const table = [
    [val, t, p],
    [q, val, p],
    [p, val, t],
    [p, q, val],
    [t, p, val],
    [val, p, q],
  ];
  const [rc, gc, bc] = table[Math.trunc(seg)] || [val, p, q];
  return {
    r: Math.max(0, Math.min(255, Math.round(f32(rc * 255)))),
    g: Math.max(0, Math.min(255, Math.round(f32(gc * 255)))),
    b: Math.max(0, Math.min(255, Math.round(f32(bc * 255)))),
  };
}

export function rgbToHex({ r, g, b }) {
  return `#${[r, g, b].map((v) => v.toString(16).padStart(2, "0")).join("").toUpperCase()}`;
}

export function locatorColorFromUuid(uuid) {
  const normalized = normalizeUuid(uuid);
  const hash = javaUuidHashCode(normalized);
  const rawRgb = { r: (hash >> 16) & 255, g: (hash >> 8) & 255, b: hash & 255 };
  const inGameRgb = setBrightnessFloat32(rawRgb, 0.9);
  const inGameHex = rgbToHex(inGameRgb);
  return {
    uuid: normalized,
    hash,
    rawHex: rgbToHex(rawRgb),
    inGameHex,
    command: `/waypoint modify @s color hex ${inGameHex.slice(1)}`,
  };
}

if (import.meta.url === `file://${process.argv[1]?.replace(/\\/g, "/")}` || process.argv[1]?.endsWith("uuid_color.js")) {
  const vectors = [
    ["Notch", "069a79f4-44e9-4726-a5be-fca90e38aaf5", "#F5688E", "#E66185"],
    ["jeb_", "853c80ef-3c37-49fd-aa49-938b674adae6", "#08807F", "#0EE6E4"],
    ["Dinnerbone", "61699b2e-d327-4a01-9f1e-0ea8c3f06bc6", "#A0B441", "#CCE653"],
    ["MHF_Steve", "c06f8906-4c8a-4911-9c29-ea1dbd1aab82", "#D68188", "#E68A92"],
    ["MHF_Alex", "6ab43178-89fd-4905-97f6-0f67d9d76fd9", "#6818C3", "#7A1CE6"],
  ];
  for (const [name, uuid, expectedRaw, expectedGame] of vectors) {
    const out = locatorColorFromUuid(uuid);
    if (out.rawHex !== expectedRaw || out.inGameHex !== expectedGame) {
      throw new Error(`Mismatch for ${name}: got ${out.rawHex}/${out.inGameHex}, expected ${expectedRaw}/${expectedGame}`);
    }
    console.log(`${name.padEnd(11)} ${out.uuid}  raw=${out.rawHex}  inGame=${out.inGameHex}`);
  }
  console.log("All 5 Java 26.2 Locator Bar UUID color test vectors passed.");
}
