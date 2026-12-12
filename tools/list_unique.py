import json
from pathlib import Path

d = json.loads(Path(r"C:\Users\Dorp\.gemini\antigravity\scratch\magical-tetris-hebrew-4k\tools\english_strings.json").read_text(encoding="utf-8"))
all_s = [x["en"] for lst in d.values() for x in lst]
uniq = sorted(set(all_s))
print(f"Total: {len(all_s)}, Unique: {len(uniq)}")
print("\n--- BANK 20 UI ---")
for x in d["bank20_ui"]:
    print(f"{x['offset']} ({x['len']:2d}): {x['en']!r}")
print("\n--- BANK 12 HUD (unique) ---")
for s in sorted(set(x["en"] for x in d["bank12_hud"])):
    print(f"  ({len(s):2d}): {s!r}")

Path(r"C:\Users\Dorp\.gemini\antigravity\scratch\magical-tetris-hebrew-4k\tools\unique_strings.txt").write_text(
    "\n".join(uniq), encoding="utf-8"
)
