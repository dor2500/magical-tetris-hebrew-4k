from pathlib import Path
from PIL import Image, ImageDraw

PROJ = Path(r"C:\Users\Dorp\.gemini\antigravity\scratch\magical-tetris-hebrew-4k")
OUT_ICO = PROJ / "src" / "app.ico"

# Create a crisp 256x256 Tetris-themed icon
img = Image.new("RGBA", (256, 256), (22, 24, 48, 255))
draw = ImageDraw.Draw(img)

# Rounded-style border
draw.rounded_rectangle([8, 8, 248, 248], radius=36, fill=(28, 34, 74, 255), outline=(255, 204, 0, 255), width=8)

# Draw a colorful T-tetromino in the center
colors = [
    (255, 59, 48),   # red
    (255, 204, 0),   # gold
    (52, 199, 89),   # green
    (0, 122, 255),   # blue
]
blocks = [
    (48, 64, colors[0]),
    (102, 64, colors[1]),
    (156, 64, colors[2]),
    (102, 118, colors[3]),
]
for bx, by, col in blocks:
    draw.rounded_rectangle([bx, by, bx + 50, by + 50], radius=8, fill=col, outline=(255, 255, 255, 220), width=3)
    draw.rectangle([bx + 8, by + 8, bx + 20, by + 16], fill=(255, 255, 255, 110))

# Gold "4K" badge at bottom
draw.rounded_rectangle([68, 184, 188, 226], radius=12, fill=(255, 204, 0, 255))
draw.text((104, 194), "4K", fill=(20, 20, 40, 255))

img.save(OUT_ICO, format="ICO", sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
img.save(PROJ / "src" / "app.png")
print("Saved", OUT_ICO, "and app.png")
