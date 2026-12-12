from pathlib import Path
from pyboy import PyBoy

PROJ = Path(r"C:\Users\Dorp\.gemini\antigravity\scratch\magical-tetris-hebrew-4k")
ROM = PROJ / "rom" / "Magical Tetris Challenge (Hebrew).gbc"
SHOTS = PROJ / "screenshots"

pyboy = PyBoy(str(ROM), window="null")

def press(btn, wait=60):
    pyboy.button_press(btn)
    for _ in range(6):
        pyboy.tick()
    pyboy.button_release(btn)
    for _ in range(wait):
        pyboy.tick()

# 1. Boot to Language Select (~750 frames)
for _ in range(750):
    pyboy.tick()
pyboy.screen.image.save(SHOTS / "01_language_select.png")

# 2. Select עברית (A) -> Name Entry
press("a", 90)
pyboy.screen.image.save(SHOTS / "02_name_entry.png")

# 3. Enter a letter and move to OK (press A, then Down/Right/Start)
press("a", 30)      # type 'A'
press("start", 60)  # jump/confirm?
pyboy.screen.image.save(SHOTS / "03_after_name.png")

# If still on name entry, press down+down+right+right or start
for _ in range(4):
    press("a", 40)
press("start", 90)
pyboy.screen.image.save(SHOTS / "04_title_or_menu.png")

# Press start again to enter Main Menu
press("start", 90)
pyboy.screen.image.save(SHOTS / "05_main_menu.png")

# Press A to enter mode / story
press("a", 90)
pyboy.screen.image.save(SHOTS / "06_mode_select.png")

press("a", 90)
pyboy.screen.image.save(SHOTS / "07_gameplay_or_story.png")

pyboy.stop()
print("Verification screenshots captured!")
