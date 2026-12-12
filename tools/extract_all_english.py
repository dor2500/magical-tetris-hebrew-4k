from pathlib import Path
import re

ROM = Path(r"C:\Users\Dorp\.gemini\antigravity\scratch\magical-tetris-hebrew-4k\rom\original.gbc").read_bytes()

# 1. Check French (Bank 0x21 = 0x084000) and German (Bank 0x22 = 0x088000) for high bytes
for name, base in [("French B21", 0x084000), ("German B22", 0x088000)]:
    chunk = ROM[base+0x2000:base+0x3500]
    high_bytes = sorted(set(b for b in chunk if 0x80 <= b <= 0xDF))
    print(f"{name} high bytes in text area:", [hex(b) for b in high_bytes])

# 2. Find all readable ASCII runs >= 4 chars across the whole ROM, grouped by bank
print("\n=== ENGLISH TEXT BY BANK ===")
for bank in range(64):
    bdata = ROM[bank*0x4000:(bank+1)*0x4000]
    # Find printable ASCII runs (0x20..0x7E) of length >= 4
    runs = []
    i = 0
    while i < len(bdata):
        if 0x20 <= bdata[i] <= 0x7E:
            j = i
            while j < len(bdata) and 0x20 <= bdata[j] <= 0x7E:
                j += 1
            if j - i >= 4:
                s = bdata[i:j].decode("ascii")
                # filter out random binary noise that happens to be 4+ ascii bytes: require at least 2 letters or space
                if sum(c.isalpha() for c in s) >= 3:
                    runs.append((i, s))
            i = j
        else:
            i += 1
    if runs:
        # Summarize
        sample = " | ".join(s[:30] for _, s in runs[:4])
        print(f"Bank 0x{bank:02X} (0x{bank*0x4000:06X}): {len(runs):3d} runs | {sample}")
