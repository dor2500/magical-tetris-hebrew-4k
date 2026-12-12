from pathlib import Path

ROM = Path(r"C:\Users\Dorp\.gemini\antigravity\scratch\magical-tetris-hebrew-4k\rom\original.gbc").read_bytes()

# Let's check Bank 0x20: where is ALL readable text in Bank 0x20?
b20 = ROM[0x080000:0x084000]
print("=== BANK 0x20 ALL READABLE RUNS (>= 3 chars with >=2 letters) ===")
i = 0
b20_runs = []
while i < len(b20):
    if 0x20 <= b20[i] <= 0x7E:
        j = i
        while j < len(b20) and 0x20 <= b20[j] <= 0x7E:
            j += 1
        s = b20[i:j].decode("ascii")
        if len(s) >= 3 and sum(c.isalpha() for c in s) >= 2:
            # Filter out obvious pointer-table runs (like A5A_AfAtA)
            if not (i < 0x120):
                b20_runs.append((i, j, s))
        i = j
    else:
        i += 1

print(f"Total Bank 0x20 runs (after 0x120): {len(b20_runs)}")
for s, e, txt in b20_runs[:40]:
    print(f"  0x{0x080000+s:06X}..0x{0x080000+e:06X} ({e-s:2d}): {txt!r}")

# Check Bank 0x12
b12 = ROM[0x048000:0x04C000]
print("\n=== BANK 0x12 READABLE RUNS (0x2800..0x4000) ===")
i = 0x2800
while i < len(b12):
    if 0x20 <= b12[i] <= 0x7E:
        j = i
        while j < len(b12) and 0x20 <= b12[j] <= 0x7E:
            j += 1
        s = b12[i:j].decode("ascii")
        if len(s) >= 3 and sum(c.isalpha() for c in s) >= 2:
            print(f"  0x{0x048000+i:06X}..0x{0x048000+j:06X} ({j-i:2d}): {s!r}")
        i = j
    else:
        i += 1
