from pathlib import Path

ROM = Path(r"C:\Users\Dorp\.gemini\antigravity\scratch\magical-tetris-hebrew-4k\rom\original.gbc").read_bytes()

# 1. Inspect Bank 0x20: find where the pointer table / data blocks are
b20 = ROM[0x080000:0x084000]
# Find all 0xFF or 0xFE blocks in b20
print("=== BANK 0x20 TEXT BLOCKS (0x2000..0x4000) ===")
i = 0
b20_texts = []
# Scan from 0x2000 to 0x4000 for readable runs or FF/FE sequences
pos = 0
while pos < 0x4000:
    if b20[pos] in (0xFF, 0xFE) and pos + 4 < 0x4000 and 0xD0 <= b20[pos+2] <= 0xD7:
        start = pos
        parts = []
        while pos < 0x4000 and b20[pos] != 0x00:
            if b20[pos] in (0xFF, 0xFE) and pos + 3 < 0x4000:
                tag = "FF" if b20[pos] == 0xFF else "FE"
                addr = int.from_bytes(b20[pos+1:pos+3], "little")
                attr = b20[pos+3]
                parts.append(f"[{tag}:{addr:04X}:{attr:02X}]")
                pos += 4
            elif 0x20 <= b20[pos] <= 0x7E:
                s = []
                while pos < 0x4000 and 0x20 <= b20[pos] <= 0x7E:
                    s.append(chr(b20[pos]))
                    pos += 1
                parts.append("".join(s))
            else:
                parts.append(f"<{b20[pos]:02X}>")
                pos += 1
        line = "".join(parts)
        if any(c.isalpha() for c in line):
            b20_texts.append((start, pos - start, line))
        pos += 1
    else:
        pos += 1

Path(r"C:\Users\Dorp\.gemini\antigravity\scratch\magical-tetris-hebrew-4k\tools\b20_ui_dump.txt").write_text(
    "\n".join(f"0x{0x080000+s:06X} (B20:{0x4000+s:04X}, len={l}): {t}" for s, l, t in b20_texts),
    encoding="utf-8"
)
print(f"Bank 0x20 UI blocks with letters: {len(b20_texts)}")
for s, l, t in b20_texts[:15]:
    print(f"  0x{0x080000+s:06X}: {t[:100]}")

# 2. Inspect Bank 0x30 (English Story Dialogue)
b30 = ROM[0x0C0000:0x0C4000]
print("\n=== BANK 0x30 FIRST 64 BYTES ===")
print(b30[:64].hex())
# Check pointer table in b30
ptrs30 = [int.from_bytes(b30[i:i+2], "little") for i in range(0, 0x200, 2)]
print("b30 first 16 ptrs:", [hex(p) for p in ptrs30[:16]])
# Find where strings start in b30
first_ascii = next(i for i in range(len(b30)) if b30[i:i+4] == b"Good")
print(f"b30 first 'Good' at B30:0x{first_ascii+0x4000:04X} (ROM 0x{0x0C0000+first_ascii:06X})")
print("Context around 'Good':", repr(b30[first_ascii-16:first_ascii+120]))

# Dump all strings in b30 from first_ascii-32 to 0x4000
# Let's see what separator is used (0x00? 0xFF?)
i = first_ascii
b30_strs = []
# Actually let's find all printable runs in b30
pos = 0
while pos < 0x4000:
    if 0x20 <= b30[pos] <= 0x7E:
        start = pos
        while pos < 0x4000 and (0x20 <= b30[pos] <= 0x7E or b30[pos] in (0x0A, 0x0D)):
            pos += 1
        s = b30[start:pos].decode("ascii", errors="replace")
        if len(s) >= 4 and sum(c.isalpha() for c in s) >= 3:
            b30_strs.append((start, pos - start, s))
    else:
        pos += 1

Path(r"C:\Users\Dorp\.gemini\antigravity\scratch\magical-tetris-hebrew-4k\tools\b30_story_dump.txt").write_text(
    "\n".join(f"0x{0x0C0000+s:06X} (B30:{0x4000+s:04X}, len={l}): {t}" for s, l, t in b30_strs),
    encoding="utf-8"
)
print(f"Bank 0x30 story strings: {len(b30_strs)}")
for s, l, t in b30_strs[:15]:
    print(f"  0x{0x0C0000+s:06X}: {t}")

# 3. Check Bank 0x28..0x2F sample
b28 = ROM[0x0A0000:0x0A4000]
print("\n=== BANK 0x28 SAMPLE ===")
print(repr(b28[0x1000:0x1080]))
