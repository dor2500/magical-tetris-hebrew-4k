import json
from pathlib import Path

ROM = Path(r"C:\Users\Dorp\.gemini\antigravity\scratch\magical-tetris-hebrew-4k\rom\original.gbc").read_bytes()

def extract_runs(start_rom, end_rom):
    items = []
    i = start_rom
    while i < end_rom:
        if 0x20 <= ROM[i] <= 0x7E:
            j = i
            while j < end_rom and 0x20 <= ROM[j] <= 0x7E:
                j += 1
            s = ROM[i:j].decode("ascii")
            # Keep if it has at least 2 letters and is not tilemap/alphabet junk
            if sum(c.isalpha() for c in s) >= 2 and not s.startswith("l$l$") and "pqrstuvwxy" not in s and "ABCDEFGHIJ" not in s and "KLMNOPQRST" not in s and "UVWXYZ" not in s:
                items.append({
                    "offset": f"0x{i:06X}",
                    "addr": i,
                    "len": j - i,
                    "en": s
                })
            i = j
        else:
            i += 1
    return items

data = {
    "bank20_ui": extract_runs(0x0820E0, 0x082E00),
    "bank12_hud": extract_runs(0x04A9F0, 0x04AE78),
    "bank28_letters": extract_runs(0x0A0B00, 0x0A4000),
    "bank30_story": extract_runs(0x0C0000, 0x0C4000),
}

for k, v in data.items():
    print(f"{k}: {len(v)} strings")

out_path = Path(r"C:\Users\Dorp\.gemini\antigravity\scratch\magical-tetris-hebrew-4k\tools\english_strings.json")
out_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
print("Saved", out_path)
