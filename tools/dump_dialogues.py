import json
from pathlib import Path

d = json.loads(Path(r"C:\Users\Dorp\.gemini\antigravity\scratch\magical-tetris-hebrew-4k\tools\english_strings.json").read_text(encoding="utf-8"))

# Save unique lines from bank28 and bank30 with their max length
for key, out_name in [("bank28_letters", "b28_unique.txt"), ("bank30_story", "b30_unique.txt")]:
    seen = {}
    for item in d[key]:
        s = item["en"]
        if s not in seen:
            seen[s] = item["len"]
    lines = [f"{ln:2d} | {s}" for s, ln in seen.items()]
    Path(rf"C:\Users\Dorp\.gemini\antigravity\scratch\magical-tetris-hebrew-4k\tools\{out_name}").write_text(
        "\n".join(lines), encoding="utf-8"
    )
    print(f"{key}: {len(seen)} unique lines -> tools/{out_name}")
