#!/usr/bin/env python3
"""
TARGETZ — Pentesting Target Manager
"""
import json, os, tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageDraw, ImageTk

DATA_FILE = os.path.expanduser("~/.targetz.json")

# ── Palette ───────────────────────────────────────────────────────────────────
BG      = "#0d0d0d"
BG2     = "#141414"
BG3     = "#1e1e1e"
FG      = "#00ff41"
FG_DIM  = "#00661a"
ACCENT  = "#00cc33"
RED     = "#ff3344"
ORANGE  = "#ff8800"
YELLOW  = "#ffcc00"
CYAN    = "#00ffee"
PURPLE  = "#cc44ff"
GRAY    = "#3a3a3a"
WHITE   = "#dddddd"
BORDER  = "#2a2a2a"

STATUS_META = {
    "ACTIVE":  {"color": FG,     "icon": "◉"},
    "PWNED":   {"color": CYAN,   "icon": "★"},
    "PENDING": {"color": YELLOW, "icon": "◌"},
    "OFFLINE": {"color": GRAY,   "icon": "○"},
    "BLOCKED": {"color": RED,    "icon": "✖"},
}

MONO    = ("Courier New", 10)
MONO_B  = ("Courier New", 10, "bold")
MONO_S  = ("Courier New", 9)
MONO_L  = ("Courier New", 12, "bold")
MONO_XL = ("Courier New", 15, "bold")


# ── Alien icon ────────────────────────────────────────────────────────────────
def make_alien_icon(size=64):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = size
    # glow halo
    d.ellipse([s*.06, s*.06, s*.94, s*.94], fill=(0, 80, 20, 60))
    # head
    d.ellipse([s*.12, s*.14, s*.88, s*.82], fill=(20, 160, 50))
    # head shine
    d.ellipse([s*.22, s*.18, s*.55, s*.38], fill=(80, 220, 100, 120))
    # left eye socket
    d.ellipse([s*.18, s*.28, s*.42, s*.52], fill=(5, 30, 10))
    # right eye socket
    d.ellipse([s*.58, s*.28, s*.82, s*.52], fill=(5, 30, 10))
    # left eye glow
    d.ellipse([s*.22, s*.31, s*.38, s*.49], fill=(0, 220, 80))
    # right eye glow
    d.ellipse([s*.62, s*.31, s*.78, s*.49], fill=(0, 220, 80))
    # left pupil
    d.ellipse([s*.27, s*.35, s*.33, s*.45], fill=(0, 0, 0))
    # right pupil
    d.ellipse([s*.67, s*.35, s*.73, s*.45], fill=(0, 0, 0))
    # eye shines
    d.ellipse([s*.29, s*.36, s*.31, s*.38], fill=(200, 255, 220))
    d.ellipse([s*.69, s*.36, s*.71, s*.38], fill=(200, 255, 220))
    # nose dots
    d.ellipse([s*.43, s*.54, s*.47, s*.58], fill=(10, 100, 30))
    d.ellipse([s*.53, s*.54, s*.57, s*.58], fill=(10, 100, 30))
    # mouth
    d.arc([s*.30, s*.60, s*.70, s*.76], start=10, end=170, fill=(10, 80, 25), width=int(s*.04))
    # left antenna
    d.line([s*.32, s*.16, s*.22, s*.02], fill=(20, 160, 50), width=int(s*.04))
    d.ellipse([s*.17, s*-.02, s*.27, s*.08], fill=(0, 220, 80))
    # right antenna
    d.line([s*.68, s*.16, s*.78, s*.02], fill=(20, 160, 50), width=int(s*.04))
    d.ellipse([s*.73, s*-.02, s*.83, s*.08], fill=(0, 220, 80))
    return img


def make_taskbar_icon():
    """32x32 icon for window decorations."""
    return ImageTk.PhotoImage(make_alien_icon(32))


# ── Data layer ────────────────────────────────────────────────────────────────
def load_targets():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE) as f:
                return json.load(f)
        except Exception:
            pass
    return []


def save_targets(targets):
    with open(DATA_FILE, "w") as f:
        json.dump(targets, f, indent=2)


# ── Add / Edit dialog ─────────────────────────────────────────────────────────
class TargetDialog(tk.Toplevel):
    def __init__(self, parent, target=None):
        super().__init__(parent)
        self.result = None
        self.configure(bg=BG)
        self.title("ADD TARGET" if not target else "EDIT TARGET")
        self.resizable(False, False)
        self.grab_set()

        lbl_kw  = dict(bg=BG, fg=FG, font=MONO_S, anchor="w")
        ent_kw  = dict(bg=BG3, fg=FG, font=MONO, insertbackground=FG,
                       relief="flat", highlightthickness=1,
                       highlightbackground=BORDER, highlightcolor=ACCENT)

        fields = [
            ("IP / Host *",    "ip"),
            ("Hostname",       "hostname"),
            ("Port(s)",        "ports"),
            ("OS / Type",      "os_type"),
        ]

        self.vars = {}
        pad = dict(padx=14, pady=4)

        tk.Label(self, text="👽  TARGET DETAILS", bg=BG, fg=ACCENT,
                 font=MONO_L).grid(row=0, column=0, columnspan=2,
                                   padx=14, pady=(14, 8), sticky="w")

        for i, (label, key) in enumerate(fields, start=1):
            tk.Label(self, text=label, **lbl_kw).grid(
                row=i, column=0, sticky="w", **pad)
            var = tk.StringVar(value=(target or {}).get(key, ""))
            ent = tk.Entry(self, textvariable=var, width=32, **ent_kw)
            ent.grid(row=i, column=1, sticky="ew", **pad)
            self.vars[key] = var
            if i == 1:
                ent.focus_set()

        # Status dropdown
        row_s = len(fields) + 1
        tk.Label(self, text="Status", **lbl_kw).grid(
            row=row_s, column=0, sticky="w", **pad)
        self.status_var = tk.StringVar(
            value=(target or {}).get("status", "PENDING"))
        status_cb = ttk.Combobox(self, textvariable=self.status_var,
                                 values=list(STATUS_META.keys()),
                                 state="readonly", width=14,
                                 font=MONO)
        status_cb.grid(row=row_s, column=1, sticky="w", **pad)

        # Notes
        row_n = row_s + 1
        tk.Label(self, text="Notes", **lbl_kw).grid(
            row=row_n, column=0, sticky="nw", **pad)
        self.notes_box = tk.Text(self, width=32, height=5,
                                 bg=BG3, fg=WHITE, font=MONO_S,
                                 insertbackground=FG, relief="flat",
                                 highlightthickness=1,
                                 highlightbackground=BORDER,
                                 highlightcolor=ACCENT)
        self.notes_box.grid(row=row_n, column=1, sticky="ew",
                            padx=14, pady=4)
        if target and target.get("notes"):
            self.notes_box.insert("1.0", target["notes"])

        # Buttons
        row_b = row_n + 1
        btn_frame = tk.Frame(self, bg=BG)
        btn_frame.grid(row=row_b, column=0, columnspan=2,
                       padx=14, pady=(8, 14), sticky="e")
        tk.Button(btn_frame, text="CANCEL", bg=BG3, fg=GRAY,
                  font=MONO_S, relief="flat", padx=10, pady=4,
                  cursor="hand2", command=self.destroy).pack(side="right", padx=(6, 0))
        tk.Button(btn_frame, text="SAVE", bg=ACCENT, fg=BG,
                  font=MONO_B, relief="flat", padx=14, pady=4,
                  cursor="hand2", command=self._save).pack(side="right")

        self.columnconfigure(1, weight=1)
        self._center(parent)

    def _center(self, parent):
        self.update_idletasks()
        px = parent.winfo_x() + parent.winfo_width()  // 2
        py = parent.winfo_y() + parent.winfo_height() // 2
        w, h = self.winfo_width(), self.winfo_height()
        self.geometry(f"+{px - w//2}+{py - h//2}")

    def _save(self):
        ip = self.vars["ip"].get().strip()
        if not ip:
            messagebox.showwarning("TARGETZ", "IP / Host is required.",
                                   parent=self)
            return
        self.result = {
            "ip":       ip,
            "hostname": self.vars["hostname"].get().strip(),
            "ports":    self.vars["ports"].get().strip(),
            "os_type":  self.vars["os_type"].get().strip(),
            "status":   self.status_var.get(),
            "notes":    self.notes_box.get("1.0", "end-1c").strip(),
        }
        self.destroy()


# ── Main window ───────────────────────────────────────────────────────────────
class TargetZ(tk.Tk):
    COLS = ("ip", "hostname", "ports", "os_type", "status")
    COL_HDR = ("IP / HOST", "HOSTNAME", "PORTS", "OS / TYPE", "STATUS")
    COL_W   = (160, 140, 120, 120, 90)

    def __init__(self):
        super().__init__()
        self.targets = load_targets()
        self._icon = make_taskbar_icon()
        self.iconphoto(True, self._icon)
        self.title("TARGETZ")
        self.configure(bg=BG)
        self.geometry("820x540")
        self.minsize(700, 420)
        self._build_style()
        self._build_ui()
        self._refresh()

    # ── Style ─────────────────────────────────────────────────────────────────
    def _build_style(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure("Treeview",
                    background=BG2, foreground=FG,
                    fieldbackground=BG2, font=MONO,
                    rowheight=26, borderwidth=0)
        s.configure("Treeview.Heading",
                    background=BG3, foreground=ACCENT,
                    font=MONO_B, relief="flat", borderwidth=0)
        s.map("Treeview",
              background=[("selected", BG3)],
              foreground=[("selected", WHITE)])
        s.map("Treeview.Heading",
              background=[("active", BG3)])
        s.configure("Vertical.TScrollbar",
                    background=BG3, troughcolor=BG,
                    arrowcolor=FG_DIM, borderwidth=0)

    # ── UI build ──────────────────────────────────────────────────────────────
    def _build_ui(self):
        # ── Header ────────────────────────────────────────────────────────────
        hdr = tk.Frame(self, bg=BG, pady=0)
        hdr.pack(fill="x")

        alien_img = make_alien_icon(42)
        self._hdr_icon = ImageTk.PhotoImage(alien_img)
        tk.Label(hdr, image=self._hdr_icon, bg=BG).pack(side="left", padx=(14, 6), pady=10)

        title_frame = tk.Frame(hdr, bg=BG)
        title_frame.pack(side="left", pady=8)
        tk.Label(title_frame, text="TARGETZ", bg=BG, fg=FG,
                 font=MONO_XL).pack(anchor="w")
        tk.Label(title_frame, text="PENTESTING TARGET MANAGER",
                 bg=BG, fg=FG_DIM, font=MONO_S).pack(anchor="w")

        self.stat_lbl = tk.Label(hdr, text="", bg=BG, fg=FG_DIM, font=MONO_S)
        self.stat_lbl.pack(side="right", padx=16)

        # divider
        tk.Frame(self, bg=BORDER, height=1).pack(fill="x")

        # ── Toolbar ───────────────────────────────────────────────────────────
        tb = tk.Frame(self, bg=BG2, pady=6)
        tb.pack(fill="x")

        def btn(parent, text, cmd, color=ACCENT, fg=BG):
            return tk.Button(parent, text=text, command=cmd,
                             bg=color, fg=fg, font=MONO_B,
                             relief="flat", padx=12, pady=5,
                             cursor="hand2", activebackground=FG,
                             activeforeground=BG)

        btn(tb, "+ ADD TARGET", self._add).pack(side="left", padx=(10, 4), pady=0)
        btn(tb, "✎  EDIT",      self._edit,   BG3, FG).pack(side="left", padx=4)
        btn(tb, "✖  REMOVE",    self._remove, BG3, RED).pack(side="left", padx=4)

        # ── Table ─────────────────────────────────────────────────────────────
        tbl_frame = tk.Frame(self, bg=BG)
        tbl_frame.pack(fill="both", expand=True, padx=10, pady=(8, 0))

        self.tree = ttk.Treeview(tbl_frame, columns=self.COLS,
                                 show="headings", selectmode="browse")
        for col, hdr_text, w in zip(self.COLS, self.COL_HDR, self.COL_W):
            self.tree.heading(col, text=hdr_text)
            self.tree.column(col, width=w, minwidth=60, anchor="w")

        vsb = ttk.Scrollbar(tbl_frame, orient="vertical",
                            command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.bind("<Double-1>", lambda e: self._edit())
        self.tree.bind("<Delete>", lambda e: self._remove())

        # ── Notes pane ────────────────────────────────────────────────────────
        tk.Frame(self, bg=BORDER, height=1).pack(fill="x", padx=10, pady=(6, 0))

        notes_frame = tk.Frame(self, bg=BG, pady=6)
        notes_frame.pack(fill="x", padx=10, pady=(0, 8))
        tk.Label(notes_frame, text="NOTES ▸", bg=BG, fg=FG_DIM,
                 font=MONO_S).pack(side="left", padx=(0, 8))
        self.notes_lbl = tk.Label(notes_frame, text="—",
                                  bg=BG, fg=WHITE, font=MONO_S,
                                  wraplength=700, anchor="w", justify="left")
        self.notes_lbl.pack(side="left", fill="x", expand=True)

    # ── Data ops ──────────────────────────────────────────────────────────────
    def _refresh(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        for i, t in enumerate(self.targets):
            status = t.get("status", "PENDING")
            meta   = STATUS_META.get(status, STATUS_META["PENDING"])
            tag    = f"status_{status}"
            vals   = (
                t.get("ip", ""),
                t.get("hostname", "—"),
                t.get("ports", "—"),
                t.get("os_type", "—"),
                f"{meta['icon']}  {status}",
            )
            self.tree.insert("", "end", iid=str(i), values=vals, tags=(tag,))
            self.tree.tag_configure(tag, foreground=FG)

        # colour the status column per-row via tags workaround:
        # tkinter doesn't support per-cell colour — we colour the whole row
        for status, meta in STATUS_META.items():
            self.tree.tag_configure(f"status_{status}",
                                    foreground=meta["color"])

        total   = len(self.targets)
        active  = sum(1 for t in self.targets if t.get("status") == "ACTIVE")
        pwned   = sum(1 for t in self.targets if t.get("status") == "PWNED")
        self.stat_lbl.config(
            text=f"TOTAL: {total}   ACTIVE: {active}   PWNED: {pwned}")

    def _selected_idx(self):
        sel = self.tree.selection()
        return int(sel[0]) if sel else None

    def _on_select(self, _=None):
        idx = self._selected_idx()
        if idx is not None:
            notes = self.targets[idx].get("notes", "") or "—"
        else:
            notes = "—"
        self.notes_lbl.config(text=notes)

    def _add(self):
        dlg = TargetDialog(self)
        self.wait_window(dlg)
        if dlg.result:
            self.targets.append(dlg.result)
            save_targets(self.targets)
            self._refresh()
            # select last
            last = str(len(self.targets) - 1)
            self.tree.selection_set(last)
            self.tree.see(last)

    def _edit(self):
        idx = self._selected_idx()
        if idx is None:
            messagebox.showinfo("TARGETZ", "Select a target first.", parent=self)
            return
        dlg = TargetDialog(self, target=self.targets[idx])
        self.wait_window(dlg)
        if dlg.result:
            self.targets[idx] = dlg.result
            save_targets(self.targets)
            self._refresh()
            self.tree.selection_set(str(idx))
            self._on_select()

    def _remove(self):
        idx = self._selected_idx()
        if idx is None:
            messagebox.showinfo("TARGETZ", "Select a target first.", parent=self)
            return
        t = self.targets[idx]
        label = t.get("hostname") or t.get("ip", "this target")
        if messagebox.askyesno("TARGETZ",
                               f"Remove  {label}  from target list?",
                               parent=self):
            self.targets.pop(idx)
            save_targets(self.targets)
            self._refresh()
            self.notes_lbl.config(text="—")


if __name__ == "__main__":
    app = TargetZ()
    app.mainloop()
