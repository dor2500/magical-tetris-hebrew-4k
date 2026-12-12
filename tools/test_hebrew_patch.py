from pathlib import Path
from pyboy import PyBoy
from hebrew_font import HEBREW_GLYPHS, glyph_to_2bpp, encode_hebrew_bytes

ORIG_ROM = Path(r"C:\Users\Dorp\.gemini\antigravity\scratch\magical-tetris-hebrew-4k\rom\original.gbc")
TEST_ROM = Path(r"C:\Users\Dorp\.gemini\antigravity\scratch\magical-tetris-hebrew-4k\rom\test_hebrew.gbc")

rom = bytearray(ORIG_ROM.read_bytes())

# 1. Patch Hebrew font into 0x07C120 + 0x80*16 = 0x07C920
FONT_BASE = 0x07C120
for idx, ch in enumerate("אבגדהוזחטיךכלםמןנסעףפץצקרשת"):
    tile_off = FONT_BASE + (0x80 + idx) * 16
    rom[tile_off:tile_off + 16] = glyph_to_2bpp(HEBREW_GLYPHS[ch])

# 2. Patch key UI strings in Bank 0x20 (exact byte-length replacements)
replacements = [
    (0x082C2C, 13, "בחר שפה בבקשה", "center"),   # PLEASE CHOOSE
    (0x082C3D, 15, "את שפת המשחק!", "center"),   # YOUR  LANGUAGE!
    (0x082C50,  7, "עברית", "left"),             # ENGLISH
    (0x0822B9, 15, "טטריס רגיל", "right"),       # STANDARD TETRIS
    (0x0822CC, 15, "טטריס הפוך", "right"),       # UPDOWN   TETRIS
    (0x0822DF, 15, "טטריס קסום", "right"),       # MAGICAL  TETRIS
    (0x0825F9, 15, "טטריס רגיל", "right"),
    (0x08294D, 15, "טטריס רגיל", "right"),
    (0x082960, 15, "טטריס הפוך", "right"),
    (0x082973, 15, "טטריס קסום", "right"),
    (0x082986, 15, "טטריס הרמוני", "right"),
]

for off, length, heb, align in replacements:
    enc = encode_hebrew_bytes(heb, fixed_len=length, align=align)
    rom[off:off + length] = enc

# 3. Fix GBC checksums
chk = 0
for b in rom[0x134:0x14D]:
    chk = (chk - b - 1) & 0xFF
rom[0x14D] = chk
rom[0x14E:0x150] = (0).to_bytes(2, "big")
gchk = sum(rom) & 0xFFFF
rom[0x14E:0x150] = gchk.to_bytes(2, "big")

TEST_ROM.write_bytes(rom)
print("Wrote", TEST_ROM)

# 4. Boot in PyBoy and capture Language Select screen
pyboy = PyBoy(str(TEST_ROM), window="null")
# Wait for intro (~720 frames)
for _ in range(750):
    pyboy.tick()
pyboy.screen.image.save(r"C:\Users\Dorp\.gemini\antigravity\scratch\magical-tetris-hebrew-4k\screenshots\test_lang_select.png")
pyboy.stop()
print("Saved test_lang_select.png")
