[Uploading README.md…]()
[README.md](https://github.com/user-attachments/files/36840669/README.md)
# Clicky

Clicky plays mechanical keyboard and mouse sounds on Windows while you type, click and play games.

## Where is the app?

After you start Clicky, a green **M** icon appears in the system tray, next to the clock (it may be hidden under the **^** arrow). There is no window. Right-click the icon to open the menu.

## Install

Download the setup fil# Clicky

Clicky plays mechanical keyboard and mouse sounds on Windows while you type, click and play games.

## Where is the app?

After you start Clicky, a green **M** icon appears in the system tray, next to the clock (it may be hidden under the **^** arrow). There is no window. Right-click the icon to open the menu.

## Install

Download the setup file from **Releases**, run it, then search for **Clicky** in the Start menu.

## Add sounds

1. Download a sound pack (links below).
2. Right-click the **M** icon and choose **Open sounds folder**.
3. Create a folder for the pack inside `keyboard` or `mouse`.
4. Extract the zip files directly into that folder (`config.json` must not be inside another folder).
5. Right-click the icon and choose **Reload sounds** to update the list.
6. Pick the sound from **Keyboard sound** or **Mouse sound**.

## Sound packs

Not included with the app. Check each pack's terms on its page.

| Sound | Download | Folder |
|---|---|---|
| CherryMX Blue - PBT keycaps | https://mechvibes.com/sound-packs/cherrymx-blue-pbt-keycaps | `sounds\keyboard\MX Blue` |
| GMMK Pro with Everglide Aqua King switches | https://mechvibes.com/sound-packs/gmmk-pro-with-everglide-aqua-king-switches | `sounds\keyboard\Aqua` |
| Mouse sounds | https://mechvibes.com/sound-packs/mouse-sounds | `sounds\mouse\Normal` |

## Menu

- **On / Off**: turn sounds on or off
- **Volume**: change loudness
- **Quit**: close the app

## Build from source

```
python -m pip install pygame-ce pynput pystray pillow pyinstaller
python -m PyInstaller --onefile --noconsole --name Clicky --hidden-import pynput.keyboard._win32 --hidden-import pynput.mouse._win32 --hidden-import pystray._win32 clicky.py
```

Then open `Clicky.iss` in Inno Setup and press F9.

## Libraries

pygame-ce (LGPL), pynput (LGPL), pystray (LGPL), Pillow (MIT-CMU)

## Credits

Made by **[Ali azizi ]** with help from Claude (Anthropic).
e from **Releases**, run it, then search for **Clicky** in the Start menu.

## Add sounds

1. Download a sound pack (links below).
2. Right-click the **M** icon and choose **Open sounds folder**.
3. Create a folder for the pack inside `keyboard` or `mouse`.
4. Extract the zip files directly into that folder (`config.json` must not be inside another folder).
5. Right-click the icon and choose **Reload sounds** to update the list.
6. Pick the sound from **Keyboard sound** or **Mouse sound**.

## Sound packs

Not included with the app. Check each pack's terms on its page.

| Sound | Download | Folder |
|---|---|---|
| CherryMX Blue - PBT keycaps | https://mechvibes.com/sound-packs/cherrymx-blue-pbt-keycaps | `sounds\keyboard\MX Blue` |
| GMMK Pro with Everglide Aqua King switches | https://mechvibes.com/sound-packs/gmmk-pro-with-everglide-aqua-king-switches | `sounds\keyboard\Aqua` |
| Mouse sounds | https://mechvibes.com/sound-packs/mouse-sounds | `sounds\mouse\Normal` |

## Menu

- **On / Off**: turn sounds on or off
- **Volume**: change loudness
- **Quit**: close the app

## Build from source

```
python -m pip install pygame-ce pynput pystray pillow pyinstaller
python -m PyInstaller --onefile --noconsole --name Clicky --hidden-import pynput.keyboard._win32 --hidden-import pynput.mouse._win32 --hidden-import pystray._win32 clicky.py
```

Then open `Clicky.iss` in Inno Setup and press F9.

## Libraries

pygame-ce (LGPL), pynput (LGPL), pystray (LGPL), Pillow (MIT-CMU)

## Credits

Made by **[Your name]** with help from Claude (Anthropic).
