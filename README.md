# Minecraft Locator Bar UUID Color (Java 26.2 Reference)

Zero-dependency JavaScript (ESM) and Python 3 reference implementation of how **Minecraft Java Edition** deterministically derives a player's default Locator Bar marker color from their 128-bit UUID (audited against Java 26.2 `WaypointColor` / `FastColor`).

> **Scope note:** This formula applies to **Minecraft Java Edition (1.21.6–26.x)**. Bedrock Edition does not have a publicly verified UUID-to-color algorithm.

## How the algorithm works

1. Fold the 128-bit UUID (`mostSigBits`, `leastSigBits`) into Java's signed 32-bit `UUID.hashCode()`:
   `(msb >>> 32) ^ msb ^ (lsb >>> 32) ^ lsb`
2. Extract the lower 24 bits as the **raw source RGB Hex** (`R`, `G`, `B`).
3. Convert raw RGB to HSB, normalize brightness (`V`) to `0.9f` using **float32 arithmetic**, and convert back to RGB to obtain the **in-game displayed Hex**.

For the full explanation, override priority (`/waypoint modify` > scoreboard team color > UUID default), and Java vs. Bedrock differences, see [How Minecraft UUID Colors Are Calculated](https://locatorbarminecraft.com/uuid-color).

## Verified test vectors

| Public Profile | Java UUID | Raw Source Hex | In-Game Displayed Hex | Override Command |
| :--- | :--- | :--- | :--- | :--- |
| `Notch` | `069a79f4-44e9-4726-a5be-fca90e38aaf5` | `#F5688E` | `#E66185` | `/waypoint modify @s color hex E66185` |
| `jeb_` | `853c80ef-3c37-49fd-aa49-938b674adae6` | `#08807F` | `#0EE6E4` | `/waypoint modify @s color hex 0EE6E4` |
| `Dinnerbone` | `61699b2e-d327-4a01-9f1e-0ea8c3f06bc6` | `#A0B441` | `#CCE653` | `/waypoint modify @s color hex CCE653` |
| `MHF_Steve` | `c06f8906-4c8a-4911-9c29-ea1dbd1aab82` | `#D68188` | `#E68A92` | `/waypoint modify @s color hex E68A92` |
| `MHF_Alex` | `6ab43178-89fd-4905-97f6-0f67d9d76fd9` | `#6818C3` | `#7A1CE6` | `/waypoint modify @s color hex 7A1CE6` |

## Quick start

### JavaScript (Node 18+ / Browser ESM)

```bash
node uuid_color.js
```

```js
import { locatorColorFromUuid } from "./uuid_color.js";

console.log(locatorColorFromUuid("069a79f4-44e9-4726-a5be-fca90e38aaf5"));
// { uuid: '069a79f4-44e9-4726-a5be-fca90e38aaf5', rawHex: '#F5688E', inGameHex: '#E66185', ... }
```

### Python 3.10+

```bash
python uuid_color.py
```

```python
from uuid_color import locator_color_from_uuid

print(locator_color_from_uuid("069a79f4-44e9-4726-a5be-fca90e38aaf5"))
```

## Interactive Web Tools (Locator Lab)

- [Locator Color Finder](https://locatorbarminecraft.com/colors) — Look up any Java username, UUID, or source Hex + export a private PNG card
- [Locator Bar Color Checker](https://locatorbarminecraft.com/colors/compare) — Compare 2–10 players for exact collisions & color-vision previews
- [Locator Bar Neighbor Finder](https://locatorbarminecraft.com/neighbor-finder) — Search 65.9M Java profiles for accounts sharing your marker color
- [Minecraft UUID Color Guide](https://locatorbarminecraft.com/uuid-color) — Formula walkthrough, Java vs. Bedrock boundaries & FAQ
- [Turn Off the Locator Bar](https://locatorbarminecraft.com/turn-off) — Version-safe commands for Java 1.21.6–1.21.10, Java 1.21.11+/26.x, Bedrock 26.30+, Paper, and Aternos

## License

MIT. Independent open-source reference; NOT AN OFFICIAL MINECRAFT PRODUCT. NOT APPROVED BY OR ASSOCIATED WITH MOJANG OR MICROSOFT.
