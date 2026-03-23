# TARGETZ

> _Track your prey. Own the grid._

A lightweight desktop app for managing pentesting targets — built for Linux with a dark terminal aesthetic and an alien mascot.

---

## Features

- **Target list** — track IP/host, hostname, open ports, OS type, and status
- **5 status levels** — `ACTIVE` · `PWNED` · `PENDING` · `OFFLINE` · `BLOCKED` (colour-coded)
- **Notes pane** — per-target notes displayed below the table
- **Add / Edit / Remove** — clean dialog with all fields, double-click to edit, `Delete` key to remove
- **Persistent** — targets saved to `~/.targetz.json` automatically
- **Desktop integration** — ships with a `.desktop` entry + alien icon for the apps menu

---

## Screenshot

```
╔══════════════════════════════════════════════════════════════╗
║  👽  TARGETZ   PENTESTING TARGET MANAGER     TOTAL:4 PWNED:1 ║
╠══════════════╦════════════╦═════════╦══════════╦════════════╣
║  IP / HOST   ║  HOSTNAME  ║  PORTS  ║ OS/TYPE  ║  STATUS    ║
╠══════════════╬════════════╬═════════╬══════════╬════════════╣
║  10.10.11.22 ║  dc01      ║  445    ║  Windows ║ ◉ ACTIVE   ║
║  10.10.11.31 ║  web01     ║  80,443 ║  Linux   ║ ★ PWNED    ║
║  192.168.1.1 ║  gateway   ║  22     ║  Router  ║ ◌ PENDING  ║
║  10.10.11.50 ║  —         ║  —      ║  —       ║ ○ OFFLINE  ║
╚══════════════╩════════════╩═════════╩══════════╩════════════╝
║  NOTES ▸  SMB signing disabled, kerberoastable SPN found     ║
╚══════════════════════════════════════════════════════════════╝
```

---

## Requirements

- Linux
- Python 3.10+
- Pillow (`pip install Pillow`)

---

## Quick Start

```bash
git clone https://github.com/sinXne0/targetz.git
cd targetz
python3 targetz.py
```

---

## Desktop Install (apps menu)

```bash
# Generate the icon and register the app
python3 - <<'EOF'
from PIL import Image, ImageDraw
import os, sys
sys.path.insert(0, '.')
exec(open('targetz.py').read().split('if __name__')[0])
os.makedirs(os.path.expanduser('~/.local/share/icons'), exist_ok=True)
make_alien_icon(256).save(os.path.expanduser('~/.local/share/icons/targetz.png'))
EOF

cp targetz.desktop ~/.local/share/applications/
# Edit the Exec= path in the .desktop file if you cloned to a different location
sed -i "s|/home/sinxneo/tools/targetz|$(pwd)|g" ~/.local/share/applications/targetz.desktop
update-desktop-database ~/.local/share/applications/
```

TARGETZ will now appear in your applications menu under **Security**.

---

## Data

Targets are stored in `~/.targetz.json`. You can back it up, share it, or edit it directly:

```json
[
  {
    "ip": "10.10.11.22",
    "hostname": "dc01",
    "ports": "445,88,389",
    "os_type": "Windows Server 2019",
    "status": "ACTIVE",
    "notes": "Kerberoastable SPN found"
  }
]
```

---

## Keyboard Shortcuts

| Key          | Action         |
|--------------|----------------|
| `Delete`     | Remove selected target |
| Double-click | Edit selected target   |

---

## Made by [sinXne0](https://github.com/sinXne0)
