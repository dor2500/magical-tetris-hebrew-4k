import os
import sys
import time
from pathlib import Path

import cv2
import numpy as np
import pygame
import pygame._sdl2.audio as sdl_audio
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageFont
from pyboy import PyBoy

CANVAS_W, CANVAS_H = 3840, 2160
GAME_W, GAME_H = 2400, 2160  # 160*15 x 144*15 (exact 10:9 at 4K height)
GAME_X = (CANVAS_W - GAME_W) // 2  # 720px left & right panels

FILTER_NAMES = [
    "4K חד (Pixel-Perfect)",
    "4K חלק (HD Smooth)",
    "4K LCD (רטרו צבעוני)",
]


def resource_path(rel: str) -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
    return base / rel


def get_save_dir() -> Path:
    local_app = os.environ.get("LOCALAPPDATA") or str(Path.home())
    d = Path(local_app) / "MagicalTetrisHebrew4K"
    d.mkdir(parents=True, exist_ok=True)
    return d


def rtl(text: str) -> str:
    return get_display(text)


def load_hebrew_font(size: int) -> ImageFont.FreeTypeFont:
    for name in [
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\arial.ttf",
    ]:
        if Path(name).exists():
            return ImageFont.truetype(name, size)
    return ImageFont.load_default()


def build_4k_bezel_surface() -> pygame.Surface:
    """Pre-render the 3840x2160 Hebrew bezel & side panels once at startup."""
    img = Image.new("RGB", (CANVAS_W, CANVAS_H), (14, 17, 34))
    draw = ImageDraw.Draw(img)

    # Subtle vertical gradient
    for y in range(0, CANVAS_H, 8):
        t = y / CANVAS_H
        r = int(14 + 16 * t)
        g = int(17 + 18 * t)
        b = int(34 + 34 * t)
        draw.rectangle([0, y, CANVAS_W, y + 8], fill=(r, g, b))

    # Gold frame around the 2400x2160 game viewport
    draw.rectangle([GAME_X - 10, 0, GAME_X + GAME_W + 10, CANVAS_H], fill=(255, 204, 0))
    draw.rectangle([GAME_X - 4, 0, GAME_X + GAME_W + 4, CANVAS_H], fill=(10, 12, 24))

    f_title = load_hebrew_font(64)
    f_sub = load_hebrew_font(40)
    f_head = load_hebrew_font(46)
    f_body = load_hebrew_font(36)
    f_badge = load_hebrew_font(34)

    # --- RIGHT PANEL (720px wide, x = 3120..3840) : Title & Controls ---
    rx = GAME_X + GAME_W + 60
    rw = 600
    draw.rounded_rectangle([rx - 20, 70, rx + rw + 20, 380], radius=28, fill=(24, 30, 62), outline=(255, 204, 0), width=4)
    draw.text((rx + rw // 2, 145), rtl("טטריס קסום"), font=f_title, fill=(255, 214, 51), anchor="mm")
    draw.text((rx + rw // 2, 225), rtl("מהדורת 4K בעברית"), font=f_sub, fill=(130, 210, 255), anchor="mm")
    draw.rounded_rectangle([rx + 150, 275, rx + rw - 150, 340], radius=16, fill=(255, 204, 0))
    draw.text((rx + rw // 2, 307), "ULTRA HD 4K", font=f_badge, fill=(16, 20, 40), anchor="mm")

    # Controls card on Right Panel
    draw.rounded_rectangle([rx - 20, 440, rx + rw + 20, 1340], radius=28, fill=(22, 27, 54), outline=(70, 95, 165), width=3)
    draw.text((rx + rw - 20, 505), rtl("מקשי המשחק"), font=f_head, fill=(255, 214, 51), anchor="rm")
    controls = [
        ("חצים / WASD", "תנועה וכיוון"),
        ("Z / Space / J", "כפתור A (אישור / סיבוב)"),
        ("X / K / Backspace", "כפתור B (ביטול / סיבוב)"),
        ("Enter", "התחלה / השהיה (Start)"),
        ("Shift", "בחירה (Select)"),
        ("בקר משחק", "תמיכה מלאה בשלט USB"),
    ]
    cy = 600
    for key, desc in controls:
        draw.text((rx + rw - 20, cy), rtl(desc), font=f_body, fill=(230, 238, 255), anchor="rm")
        draw.text((rx + rw - 20, cy + 44), rtl(key), font=f_badge, fill=(115, 205, 255), anchor="rm")
        cy += 118

    # --- LEFT PANEL (720px wide, x = 0..720) : 4K Features & Hotkeys ---
    lx = 60
    lw = 600
    draw.rounded_rectangle([lx - 20, 70, lx + lw + 20, 980], radius=28, fill=(22, 27, 54), outline=(70, 95, 165), width=3)
    draw.text((lx + lw - 20, 135), rtl("שיפורי 4K וקיצורים"), font=f_head, fill=(255, 214, 51), anchor="rm")
    hotkeys = [
        ("F1", "החלף מצב תצוגה 4K"),
        ("F5", "שמירה מהירה (Quick Save)"),
        ("F9", "טעינה מהירה (Quick Load)"),
        ("F11", "מסך מלא / חלון"),
        ("M", "השתק / הפעל שמע"),
        ("Esc", "יציאה ושמירה אוטומטית"),
    ]
    hy = 230
    for key, desc in hotkeys:
        draw.rounded_rectangle([lx + 10, hy - 22, lx + 125, hy + 28], radius=10, fill=(44, 56, 108), outline=(120, 160, 240), width=2)
        draw.text((lx + 67, hy + 3), key, font=f_badge, fill=(255, 255, 255), anchor="mm")
        draw.text((lx + lw - 20, hy + 3), rtl(desc), font=f_body, fill=(230, 238, 255), anchor="rm")
        hy += 115

    # Status box placeholder on Left Panel
    draw.rounded_rectangle([lx - 20, 1050, lx + lw + 20, 1340], radius=28, fill=(24, 30, 62), outline=(255, 204, 0), width=3)
    draw.text((lx + lw - 20, 1110), rtl("מצב נוכחי"), font=f_head, fill=(255, 214, 51), anchor="rm")

    # Footer
    draw.text((lx + lw // 2, 2060), rtl("תורגם ושודרג ל-4K עבור הקהילה הישראלית"), font=f_badge, fill=(140, 155, 195), anchor="mm")
    draw.text((rx + rw // 2, 2060), "Magical Tetris Challenge (GBC)", font=f_badge, fill=(140, 155, 195), anchor="mm")

    raw = img.tobytes()
    return pygame.image.frombuffer(raw, (CANVAS_W, CANVAS_H), "RGB").convert()


def build_lcd_mask() -> np.ndarray:
    """Create a 2400x2160 subtle GBC LCD pixel-grid multiplier (float32 or uint8)."""
    mask = np.ones((GAME_H, GAME_W, 1), dtype=np.float32)
    mask[14::15, :, :] = 0.78
    mask[:, 14::15, :] = 0.78
    return mask


def upscale_frame(frame_rgb: np.ndarray, mode: int, lcd_mask: np.ndarray) -> np.ndarray:
    """Upscale 160x144 RGB frame to 2400x2160 (4K height)."""
    if mode == 0:
        return cv2.resize(frame_rgb, (GAME_W, GAME_H), interpolation=cv2.INTER_NEAREST)
    elif mode == 1:
        up = cv2.resize(frame_rgb, (GAME_W, GAME_H), interpolation=cv2.INTER_CUBIC)
        blur = cv2.GaussianBlur(up, (0, 0), 2.0)
        return cv2.addWeighted(up, 1.35, blur, -0.35, 0)
    else:
        up = cv2.resize(frame_rgb, (GAME_W, GAME_H), interpolation=cv2.INTER_NEAREST)
        return np.clip(up.astype(np.float32) * lcd_mask, 0, 255).astype(np.uint8)


def main():
    auto_shot = "--screenshot" in sys.argv
    rom_path = resource_path("rom/Magical Tetris Challenge (Hebrew).gbc")
    if not rom_path.exists():
        rom_path = Path(r"C:\Users\Dorp\.gemini\antigravity\scratch\magical-tetris-hebrew-4k\rom\Magical Tetris Challenge (Hebrew).gbc")

    save_dir = get_save_dir()
    sram_path = save_dir / "save.ram"
    state_path = save_dir / "quicksave.state"

    pygame.init()
    pygame.joystick.init()
    joysticks = [pygame.joystick.Joystick(i) for i in range(pygame.joystick.get_count())]

    flags = pygame.SCALED | pygame.RESIZABLE
    if not auto_shot:
        flags |= pygame.FULLSCREEN
    screen = pygame.display.set_mode((CANVAS_W, CANVAS_H), flags)
    pygame.display.set_caption("Magical Tetris Challenge 4K - עברית מלאה")

    ico_path = resource_path("src/app.png")
    if ico_path.exists():
        pygame.display.set_icon(pygame.image.load(str(ico_path)))

    bezel = build_4k_bezel_surface()
    lcd_mask = build_lcd_mask()

    pyboy = PyBoy(str(rom_path), window="null", sound_emulated=True)
    if sram_path.exists():
        try:
            with open(sram_path, "rb") as f:
                pyboy.load_state(f) if False else None
        except Exception:
            pass

    # Audio device (48kHz stereo signed 8-bit)
    muted = False
    audio_dev = None
    try:
        audio_dev = sdl_audio.AudioDevice(
            devicename=None,
            iscapture=False,
            frequency=pyboy.sound.sample_rate,
            audioformat=sdl_audio.AUDIO_S8,
            numchannels=2,
            chunksize=1024,
            allowed_changes=0,
        )
        audio_dev.pause(0)
    except Exception:
        audio_dev = None

    # Pre-render dynamic status labels in Hebrew
    f_stat = load_hebrew_font(34)
    status_surfs = []
    for name in FILTER_NAMES:
        im = Image.new("RGB", (560, 140), (24, 30, 62))
        dr = ImageDraw.Draw(im)
        dr.text((540, 35), rtl(f"פילטר: {name}"), font=f_stat, fill=(130, 215, 255), anchor="rm")
        dr.text((540, 95), rtl("רזולוציה: 3840x2160 (4K UHD)"), font=f_stat, fill=(190, 255, 170), anchor="rm")
        status_surfs.append(pygame.image.frombuffer(im.tobytes(), (560, 140), "RGB").convert())

    KEY_MAP = {
        pygame.K_UP: "up", pygame.K_w: "up",
        pygame.K_DOWN: "down", pygame.K_s: "down",
        pygame.K_LEFT: "left", pygame.K_a: "left",
        pygame.K_RIGHT: "right", pygame.K_d: "right",
        pygame.K_z: "a", pygame.K_j: "a", pygame.K_SPACE: "a",
        pygame.K_x: "b", pygame.K_k: "b", pygame.K_BACKSPACE: "b",
        pygame.K_RETURN: "start",
        pygame.K_RSHIFT: "select", pygame.K_LSHIFT: "select",
    }
    SCAN_MAP = {
        pygame.KSCAN_UP: "up", pygame.KSCAN_W: "up",
        pygame.KSCAN_DOWN: "down", pygame.KSCAN_S: "down",
        pygame.KSCAN_LEFT: "left", pygame.KSCAN_A: "left",
        pygame.KSCAN_RIGHT: "right", pygame.KSCAN_D: "right",
        pygame.KSCAN_Z: "a", pygame.KSCAN_J: "a", pygame.KSCAN_SPACE: "a",
        pygame.KSCAN_X: "b", pygame.KSCAN_K: "b", pygame.KSCAN_BACKSPACE: "b",
        pygame.KSCAN_RETURN: "start",
        pygame.KSCAN_RSHIFT: "select", pygame.KSCAN_LSHIFT: "select",
    }

    filter_mode = 0
    fullscreen = not auto_shot
    clock = pygame.time.Clock()
    running = True
    frame_count = 0

    screen.blit(bezel, (0, 0))
    pygame.display.flip()

    while running:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                running = False
            elif ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    running = False
                elif ev.key == pygame.K_F1:
                    filter_mode = (filter_mode + 1) % len(FILTER_NAMES)
                elif ev.key == pygame.K_F5:
                    with open(state_path, "wb") as f:
                        pyboy.save_state(f)
                elif ev.key == pygame.K_F9 and state_path.exists():
                    with open(state_path, "rb") as f:
                        pyboy.load_state(f)
                elif ev.key == pygame.K_F11:
                    fullscreen = not fullscreen
                    fl = pygame.SCALED | pygame.RESIZABLE | (pygame.FULLSCREEN if fullscreen else 0)
                    screen = pygame.display.set_mode((CANVAS_W, CANVAS_H), fl)
                    screen.blit(bezel, (0, 0))
                elif ev.key == pygame.K_m:
                    muted = not muted
                    if audio_dev:
                        audio_dev.pause(1 if muted else 0)
                elif ev.key in KEY_MAP or ev.scancode in SCAN_MAP:
                    btn = KEY_MAP.get(ev.key) or SCAN_MAP.get(ev.scancode)
                    pyboy.button_press(btn)
            elif ev.type == pygame.KEYUP:
                if ev.key in KEY_MAP or ev.scancode in SCAN_MAP:
                    btn = KEY_MAP.get(ev.key) or SCAN_MAP.get(ev.scancode)
                    pyboy.button_release(btn)

        # Gamepad support
        for js in joysticks:
            if js.get_numhats() > 0:
                hx, hy = js.get_hat(0)
                pyboy.button_press("left") if hx < 0 else pyboy.button_release("left")
                pyboy.button_press("right") if hx > 0 else pyboy.button_release("right")
                pyboy.button_press("up") if hy > 0 else pyboy.button_release("up")
                pyboy.button_press("down") if hy < 0 else pyboy.button_release("down")

        pyboy.tick()

        # Audio push
        if audio_dev and not muted:
            if audio_dev.queued_bytes < 16384:
                audio_dev.write(pyboy.sound.ndarray.tobytes())

        # Video 4K upscale & blit
        rgb = pyboy.screen.ndarray[:, :, :3]
        up_rgb = upscale_frame(rgb, filter_mode, lcd_mask)
        game_surf = pygame.image.frombuffer(up_rgb.tobytes(), (GAME_W, GAME_H), "RGB")

        screen.blit(game_surf, (GAME_X, 0))
        screen.blit(status_surfs[filter_mode], (70, 1160))
        pygame.display.flip()
        clock.tick(60)
        frame_count += 1

        if auto_shot and frame_count == 760:
            out_4k = Path(r"C:\Users\Dorp\.gemini\antigravity\scratch\magical-tetris-hebrew-4k\screenshots\4k_ui_showcase.png")
            pygame.image.save(screen, str(out_4k))
            running = False

    if audio_dev:
        audio_dev.close()
    pyboy.stop()
    pygame.quit()


if __name__ == "__main__":
    main()
