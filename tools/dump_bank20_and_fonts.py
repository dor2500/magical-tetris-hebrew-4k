from pathlib import Path
from PIL import Image

ROM_PATH = Path(r"C:\Users\Dorp\.gemini\antigravity\scratch\magical-tetris-hebrew-4k\rom\original.gbc")
data = ROM_PATH.read_bytes()

# 1. Dump Bank 0x20 pointer table and strings
b20 = data[0x080000:0x084000]
ptrs = []
for i in range(0, 0x120, 2):
    p = int.from_bytes(b20[i:i+2], "little")
    ptrs.append(p)
print(f"Bank 0x20 first 144 pointers: min=0x{min(ptrs):04X}, max=0x{max(ptrs):04X}")

# Find where pointer table ends (first pointer value)
table_end = min(ptrs) - 0x4000
print(f"Pointer table size: {table_end} bytes ({table_end//2} entries)")

ptrs = [int.from_bytes(b20[i:i+2], "little") for i in range(0, table_end, 2)]
unique_ptrs = sorted(set(ptrs))
print(f"Unique string pointers: {len(unique_ptrs)}, last string ends before 0x{max(unique_ptrs):04X}")

def decode_str(buf, off):
    out = []
    i = off
    while i < len(buf):
        b = buf[i]
        if b == 0:
            break
        elif b in (0xFF, 0xFE):
            tag = "FF" if b == 0xFF else "FE"
            if i + 3 < len(buf):
                addr = int.from_bytes(buf[i+1:i+3], "little")
                attr = buf[i+3]
                out.append(f"[{tag}:{addr:04X}:{attr:02X}]")
                i += 4
            else:
                out.append(f"[{tag}]")
                i += 1
        elif 0x20 <= b < 0x7F:
            out.append(chr(b))
            i += 1
        else:
            out.append(f"<{b:02X}>")
            i += 1
    return "".join(out), i + 1

out_lines = []
for idx, p in enumerate(unique_ptrs):
    s, end_i = decode_str(b20, p - 0x4000)
    out_lines.append(f"{idx:03d} @0x{p:04X} (ROM 0x{0x080000 + p - 0x4000:06X}, len={end_i - (p - 0x4000)}): {s}")

Path(r"C:\Users\Dorp\.gemini\antigravity\scratch\magical-tetris-hebrew-4k\tools\bank20_strings.txt").write_text("\n".join(out_lines), encoding="utf-8")
print(f"Wrote {len(out_lines)} strings to tools/bank20_strings.txt")
print("First 25 strings:")
for line in out_lines[:25]:
    print(" ", line)

# 2. Check Bank 0x0F0000..0x0F1000 (is that the font?)
def render_tiles_2bpp(chunk, cols=16):
    num_tiles = len(chunk) // 16
    rows = (num_tiles + cols - 1) // cols
    img = Image.new("L", (cols * 8, rows * 8), 255)
    px = img.load()
    pal = [255, 170, 85, 0]
    for t in range(num_tiles):
        tx = (t % cols) * 8
        ty = (t // cols) * 8
        for y in range(8):
            lo = chunk[t*16 + y*2]
            hi = chunk[t*16 + y*2 + 1]
            for x in range(8):
                bit = 7 - x
                val = ((lo >> bit) & 1) | (((hi >> bit) & 1) << 1)
                px[tx + x, ty + y] = pal[val]
    return img

img_f0 = render_tiles_2bpp(data[0x0F0000:0x0F1000], cols=16)
img_f0.resize((img_f0.width*3, img_f0.height*3), Image.NEAREST).save(
    r"C:\Users\Dorp\.gemini\antigravity\scratch\magical-tetris-hebrew-4k\screenshots\tiles_0F0000.png"
)
print("Saved tiles_0F0000.png")

# Also check if there are 1bpp fonts or other 2bpp fonts by booting into English menu and checking VRAM 0x8800..0x9800
from pyboy import PyBoy
pyboy = PyBoy(str(ROM_PATH), window="null")
for _ in range(180):
    pyboy.tick()
# Press A on English
for btn in ["start", "a"]:
    pyboy.button_press(btn)
    for _ in range(8): pyboy.tick()
    pyboy.button_release(btn)
    for _ in range(60): pyboy.tick()
pyboy.screen.image.save(r"C:\Users\Dorp\.gemini\antigravity\scratch\magical-tetris-hebrew-4k\screenshots\orig_lang_or_title.png")

vram = bytes(pyboy.memory[0x8000:0x9800])
# Render full VRAM 0x8000..0x9800 (384 tiles)
img_vram = render_tiles_2bpp(vram, cols=16)
img_vram.resize((img_vram.width*3, img_vram.height*3), Image.NEAREST).save(
    r"C:\Users\Dorp\.gemini\antigravity\scratch\magical-tetris-hebrew-4k\screenshots\vram_tiles.png"
)
pyboy.stop()
print("Saved vram_tiles.png")
