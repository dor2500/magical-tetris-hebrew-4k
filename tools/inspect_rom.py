import sys
from pathlib import Path
from pyboy import PyBoy

ROM_PATH = Path(r"C:\Users\Dorp\.gemini\antigravity\scratch\magical-tetris-hebrew-4k\rom\original.gbc")
data = ROM_PATH.read_bytes()

print("=== ROM HEADER ===")
title = data[0x134:0x143].rstrip(b"\x00").decode("ascii", errors="replace")
cgb_flag = data[0x143]
cart_type = data[0x147]
rom_size_code = data[0x148]
ram_size_code = data[0x149]
header_chk = data[0x14D]
global_chk = int.from_bytes(data[0x14E:0x150], "big")
print(f"Title: {title!r}")
print(f"CGB Flag: 0x{cgb_flag:02X}, Cart: 0x{cart_type:02X}, ROM size code: 0x{rom_size_code:02X}, RAM: 0x{ram_size_code:02X}")
print(f"Header Checksum: 0x{header_chk:02X}, Global Checksum: 0x{global_chk:04X}")

print("\n=== ASCII SEARCH ===")
keywords = [b"TETRIS", b"MAGICAL", b"MICKEY", b"MINNIE", b"DONALD", b"GOOFY", b"ENGLISH", b"SCORE", b"GAME OVER", b"OPTION", b"STORY", b"ARCADE", b"ENDLESS", b"PUZZLE"]
for kw in keywords:
    idx = 0
    hits = []
    while True:
        idx = data.find(kw, idx)
        if idx == -1:
            break
        bank = idx // 0x4000
        off = idx % 0x4000
        hits.append(f"0x{idx:06X} (B{bank:02X}:{off:04X})")
        idx += 1
    if hits:
        print(f"  {kw.decode()}: {', '.join(hits[:10])}" + (f" (+{len(hits)-10} more)" if len(hits) > 10 else ""))

print("\n=== BOOTING IN PYBOY ===")
pyboy = PyBoy(str(ROM_PATH), window="null")
for _ in range(180):
    pyboy.tick()
pyboy.screen.image.save(r"C:\Users\Dorp\.gemini\antigravity\scratch\magical-tetris-hebrew-4k\screenshots\orig_boot_180.png")

# Press Start/A a few times to get to language/main menu
for btn in ["start", "a", "a"]:
    pyboy.button_press(btn)
    for _ in range(10):
        pyboy.tick()
    pyboy.button_release(btn)
    for _ in range(90):
        pyboy.tick()
pyboy.screen.image.save(r"C:\Users\Dorp\.gemini\antigravity\scratch\magical-tetris-hebrew-4k\screenshots\orig_menu.png")

# Dump VRAM (bank 0 and bank 1)
# In PyBoy, memory[0x8000:0x9800] is current VRAM bank; let's just check what's in VRAM
vram0 = bytes(pyboy.memory[0x8000:0x9800])
print(f"VRAM sample non-zero bytes: {sum(1 for b in vram0 if b != 0)} / {len(vram0)}")
pyboy.stop()
print("Screenshots saved.")
