import json
from pathlib import Path
from hebrew_font import HEBREW_GLYPHS, glyph_to_2bpp, encode_hebrew_bytes
from translations import UI_MAP, STORY_MAP

PROJ = Path(r"C:\Users\Dorp\.gemini\antigravity\scratch\magical-tetris-hebrew-4k")
ORIG_ROM = PROJ / "rom" / "original.gbc"
OUT_ROM = PROJ / "rom" / "Magical Tetris Challenge (Hebrew).gbc"
STRINGS_JSON = PROJ / "tools" / "english_strings.json"

rom = bytearray(ORIG_ROM.read_bytes())
data = json.loads(STRINGS_JSON.read_text(encoding="utf-8"))

# 1. Patch Hebrew 8x8 font into 0x07C120 + 0x80*16
FONT_BASE = 0x07C120
for idx, ch in enumerate("אבגדהוזחטיךכלםמןנסעףפץצקרשת"):
    tile_off = FONT_BASE + (0x80 + idx) * 16
    rom[tile_off:tile_off + 16] = glyph_to_2bpp(HEBREW_GLYPHS[ch])

# 2. Patch strings
patched = 0
missing = set()
truncated = []

def apply_section(items, mapping, align="right"):
    global patched
    for item in items:
        en = item["en"]
        if en not in mapping:
            # Skip non-text tilemap runs if any slipped through
            if any(w in en for w in ["pqrstuv", "wxyz", "@ABC", ")*+,", "9:;<", "6789", "&'()", "VER."]):
                continue
            missing.add(en)
            continue
        heb = mapping[en]
        orig_len = item["len"]
        # Check raw visual length before padding
        raw_enc = encode_hebrew_bytes(heb, fixed_len=None)
        if len(raw_enc) > orig_len:
            truncated.append((en, heb, len(raw_enc), orig_len))
        enc = encode_hebrew_bytes(heb, fixed_len=orig_len, align=align)
        addr = item["addr"]
        rom[addr:addr + orig_len] = enc
        patched += 1

apply_section(data["bank20_ui"], UI_MAP, align="center")
apply_section(data["bank12_hud"], UI_MAP, align="center")
apply_section(data["bank28_letters"], STORY_MAP, align="right")
apply_section(data["bank30_story"], STORY_MAP, align="right")

# 3. Fix GBC checksums
chk = 0
for b in rom[0x134:0x14D]:
    chk = (chk - b - 1) & 0xFF
rom[0x14D] = chk
rom[0x14E:0x150] = (0).to_bytes(2, "big")
gchk = sum(rom) & 0xFFFF
rom[0x14E:0x150] = gchk.to_bytes(2, "big")

OUT_ROM.write_bytes(rom)
print(f"Patched {patched} string occurrences -> {OUT_ROM}")
print(f"Missing translations: {len(missing)}")
for m in sorted(missing)[:30]:
    print("  MISSING:", repr(m))
print(f"Truncated translations: {len(truncated)}")
for t in truncated[:30]:
    print("  TRUNCATED:", t)
