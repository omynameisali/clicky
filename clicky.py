"""Clicky: mechanical keyboard and mouse sounds from the Windows tray."""
import ctypes
import json
import math
import random
import struct
import sys
import wave
import os
from pathlib import Path

import pygame
import pystray
from PIL import Image, ImageDraw, ImageFont
from pynput import keyboard, mouse

BASE = Path(sys.executable if getattr(sys, "frozen", False) else __file__).resolve().parent
SOUNDS = BASE / "sounds"
CONFIG = BASE / "config.json"
EXTS = {".wav", ".ogg", ".mp3"}

settings = {"enabled": True, "keyboard": "default", "mouse": "default", "volume": 70}
loaded = {"keyboard": {}, "mouse": {}}
held = set()


def make_click(path, freq):
    """Create a simple built-in click so the app works without downloads."""
    path.parent.mkdir(parents=True, exist_ok=True)
    rate = 44100
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(rate)
        frames = bytearray()
        for i in range(int(rate * 0.035)):
            fade = math.exp(-i / (rate * 0.005))
            v = 0.6 * math.sin(2 * math.pi * freq * i / rate) + 0.4 * random.uniform(-1, 1)
            frames += struct.pack("<h", int(v * fade * 20000))
        f.writeframes(bytes(frames))


def profiles(kind):
    return sorted(p.name for p in (SOUNDS / kind).iterdir() if p.is_dir())


def load_pack(folder):
    """Read a Mechvibes sound pack (a folder that has config.json)."""
    cfg = json.loads((folder / "config.json").read_text(encoding="utf-8-sig"))
    defines = cfg.get("defines") or cfg.get("definitions") or {}
    special = {"57": "space", "28": "enter", "14": "backspace",
               "Space": "space", "Enter": "enter", "Backspace": "backspace"}
    sprite_name = cfg.get("audio_file") or cfg.get("sound")
    raw = None
    if sprite_name and (folder / sprite_name).is_file():
        raw = pygame.mixer.Sound(str(folder / sprite_name)).get_raw()
    rate, size, channels = pygame.mixer.get_init()
    frame = abs(size) // 8 * channels
    result = {}
    for code, value in defines.items():
        try:
            if isinstance(value, str):  # one file per key
                sound = pygame.mixer.Sound(str(folder / value))
            else:  # a slice of one long file, times in milliseconds
                if isinstance(value, dict):
                    start, end = value["timing"][0]
                else:
                    start, end = value[0], value[0] + value[1]
                a = int(start * rate / 1000) * frame
                b = int(end * rate / 1000) * frame
                sound = pygame.mixer.Sound(buffer=raw[a:b])
        except (pygame.error, TypeError, KeyError, IndexError, ValueError):
            continue
        sound.set_volume(settings["volume"] / 100)
        result[special.get(code, "key" + code)] = sound
    return result


def load(kind):
    if settings[kind] not in profiles(kind):
        settings[kind] = "default"
    folder = SOUNDS / kind / settings[kind]
    if (folder / "config.json").is_file():
        try:
            loaded[kind] = load_pack(folder)
        except (OSError, ValueError, pygame.error):
            loaded[kind] = {}  # broken pack
        return
    result = {}
    for f in folder.iterdir():
        if f.suffix.lower() in EXTS:
            try:
                sound = pygame.mixer.Sound(str(f))
                sound.set_volume(settings["volume"] / 100)
                result[f.stem.lower()] = sound
            except pygame.error:
                pass  # skip broken files
    loaded[kind] = result


def reload_all():
    load("keyboard")
    load("mouse")


def save():
    try:
        CONFIG.write_text(json.dumps(settings), encoding="utf-8")
    except OSError:
        pass


def play(kind, name):
    if not settings["enabled"]:
        return
    bank = loaded[kind]
    sound = bank.get(name)
    if sound is None:
        # Any file that is not reserved for a special key is a normal click
        reserved = ("space", "enter", "backspace", "left", "right", "middle")
        normal = [s for n, s in bank.items() if n not in reserved and not n.startswith("release")]
        sound = random.choice(normal or list(bank.values()) or [None])
    if sound:
        sound.play()


def key_id(key):
    return getattr(key, "vk", None) or getattr(getattr(key, "value", None), "vk", None) or str(key)


def on_press(key):
    k = key_id(key)
    if k in held:  # ignore auto-repeat while a key (like W) is held
        return
    held.add(k)
    play("keyboard", getattr(key, "name", ""))


def on_release(key):
    held.discard(key_id(key))
    if "release" in loaded["keyboard"]:
        play("keyboard", "release")


def on_click(x, y, button, pressed):
    if pressed:
        play("mouse", button.name)
    elif "release" in loaded["mouse"]:
        play("mouse", "release")


def make_icon():
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    color = (40, 170, 90) if settings["enabled"] else (120, 120, 120)
    d.rounded_rectangle((2, 2, 62, 62), radius=14, fill=color)
    try:
        font = ImageFont.truetype("arialbd.ttf", 40)
    except OSError:
        font = ImageFont.load_default()
    d.text((32, 32), "M", font=font, fill="white", anchor="mm")
    return img


def toggle(icon, item):
    settings["enabled"] = not settings["enabled"]
    icon.icon = make_icon()
    save()


def profile_menu(kind):
    def entry(name):
        def choose(icon, item):
            settings[kind] = name
            load(kind)
            save()
        return pystray.MenuItem(name, choose, radio=True,
                                checked=lambda item: settings[kind] == name)
    return pystray.Menu(lambda: (entry(n) for n in profiles(kind)))


def volume_entry(value):
    def choose(icon, item):
        settings["volume"] = value
        reload_all()
        save()
    return pystray.MenuItem(f"{value}%", choose, radio=True,
                            checked=lambda item: settings["volume"] == value)


def refresh(icon, item):
    reload_all()
    icon.update_menu()


def main():
    # Only one copy may run, otherwise every click would sound twice
    mutex = ctypes.windll.kernel32.CreateMutexW(None, False, "ClickyMutex")
    if ctypes.windll.kernel32.GetLastError() == 183:  # already running
        return
    for kind, freq in (("keyboard", 2500), ("mouse", 4000)):
        folder = SOUNDS / kind / "default"
        if not folder.exists() or not any(folder.iterdir()):
            make_click(folder / "click.wav", freq)

    try:
        settings.update(json.loads(CONFIG.read_text(encoding="utf-8")))
    except (OSError, ValueError):
        pass

    pygame.mixer.pre_init(44100, -16, 2, 256)  # small buffer = low delay
    pygame.mixer.init()
    pygame.mixer.set_num_channels(32)
    reload_all()

    keys = keyboard.Listener(on_press=on_press, on_release=on_release)
    clicks = mouse.Listener(on_click=on_click)
    keys.start()
    clicks.start()

    menu = pystray.Menu(
        pystray.MenuItem("On / Off", toggle, default=True,
                         checked=lambda item: settings["enabled"]),
        pystray.MenuItem("Keyboard sound", profile_menu("keyboard")),
        pystray.MenuItem("Mouse sound", profile_menu("mouse")),
        pystray.MenuItem("Volume", pystray.Menu(*(volume_entry(v) for v in (25, 50, 70, 100)))),
        pystray.MenuItem("Open sounds folder", lambda icon, item: os.startfile(SOUNDS)),
        pystray.MenuItem("Reload sounds", refresh),
        pystray.MenuItem("Quit", lambda icon, item: icon.stop()),
    )
    pystray.Icon("clicky", make_icon(), "Clicky", menu).run()

    keys.stop()
    clicks.stop()


if __name__ == "__main__":
    main()
