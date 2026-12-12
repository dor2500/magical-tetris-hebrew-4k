from pathlib import Path
from pyboy import PyBoy

ROM_PATH = Path(r"C:\Users\Dorp\.gemini\antigravity\scratch\magical-tetris-hebrew-4k\rom\original.gbc")
data = ROM_PATH.read_bytes()

# 1. Inspect Bank 0x20 (0x080000 - 0x084000)
b20 = data[0x080000:0x084000]
print("=== BANK 0x20 FIRST 128 BYTES (HEX) ===")
for i in range(0, 128, 16):
    print(f"{0x4000+i:04X}: " + " ".join(f"{b:02X}" for b in b20[i:i+16]))

print("\n=== SAMPLE STRINGS IN BANK 0x20 AROUND 0x22C0 ===")
print(repr(b20[0x22B0:0x2350]))
print("\n=== SAMPLE STRINGS IN BANK 0x20 AROUND 0x2C00 ===")
print(repr(b20[0x2C00:0x2CF0]))

# 2. Inspect Bank 0x12 around 0x29E0
b12 = data[0x048000:0x04C000]
print("\n=== SAMPLE STRINGS IN BANK 0x12 AROUND 0x29E0 ===")
print(repr(b12[0x29E0:0x2B50]))

# 3. Boot PyBoy into menu and find font tiles in VRAM and ROM
pyboy = PyBoy(str(ROM_PATH), window="null")
for _ in range(180):
    pyboy.tick()
for btn in ["start", "a", "a"]:
    pyboy.button_press(btn)
    for _ in range(10):
        pyboy.tick()
    pyboy.button_release(btn)
    for _ in range(90):
        pyboy.tick()

# Check VRAM 0x8000..0x9800 in both banks (write 0/1 to 0xFF4F VBK if needed, or read tilemap 0x9800..0x9C00)
tilemap = bytes(pyboy.memory[0x9800:0x9C00])
print("\n=== NON-EMPTY TILEMAP ROWS ===")
for r in range(18):
    row = tilemap[r*32:r*32+20]
    if any(x != 0 for x in row):
        print(f"Row {r:02d}: " + " ".join(f"{x:02X}" for x in row))

# Search ROM for 16-byte tiles from VRAM 0x8000..0x9800 (and 0x8800..0x9800)
vram = bytes(pyboy.memory[0x8000:0x9800])
matches = {}
for t in range(384):
    tile = vram[t*16:(t+1)*16]
    if any(tile) and tile.count(0) < 15:
        pos = data.find(tile)
        if pos != -1:
            matches[t] = pos

print(f"\nFound {len(matches)} VRAM tiles directly in ROM (uncompressed!):")
# Group by bank/region
regions = {}
for t, pos in sorted(matches.items()):
    reg = pos & ~0xFFF
    regions.setdefault(reg, []).append((t, pos))
for reg, items in sorted(regions.items()):
    print(f"  Region 0x{reg:06X}: {len(items)} tiles, e.g. VRAM tile 0x{items[0][0]:02X} -> ROM 0x{items[0][1]:06X} .. VRAM 0x{items[-1][0]:02X} -> ROM 0x{items[-1][1]:06X}")

pyboy.stop()
