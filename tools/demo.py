#!/usr/bin/env python3
"""Record the README demo GIF of the real app, without showing a window on your screen:
    dbus-run-session -- tools/headless.sh python3 tools/demo.py   (a private, invisible GNOME screen)
Needs ffmpeg and Pillow. Writes docs/demo.gif. Nothing is fixed – the demo only opens pages."""
import os, shutil, subprocess, sys, tempfile
os.environ.setdefault("DISTROFIX_LANG", "en")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
OUT = os.path.join(HERE, "..", "docs", "demo.gif")
import app  # noqa: E402
import core  # noqa: E402
from gi.repository import Adw, Gdk, Gio, GLib, Graphene, Gtk  # noqa: E402
from PIL import Image  # noqa: E402

FPS = 10
W, H = 1000, 700
frames = tempfile.mkdtemp(prefix="distrofix-demo-")
n = {"i": 0}


def grab(win):
    snap = Gtk.Snapshot()
    bg = Gdk.RGBA()
    bg.parse("#222226")
    snap.append_color(bg, Graphene.Rect().init(0, 0, W, H))
    Gtk.WidgetPaintable(widget=win.get_child()).snapshot(snap, W, H)
    tex = win.get_renderer().render_texture(snap.to_node(), Graphene.Rect().init(0, 0, W, H))
    f = os.path.join(frames, f"{n['i']:04d}.png")
    tex.save_to_png(f)
    # between two drawn frames the snapshot can come back empty: repeat the last good frame instead
    if Image.open(f).convert("L").getextrema()[1] < 80:
        if n["i"] == 0:
            return True
        shutil.copy(os.path.join(frames, f"{n['i'] - 1:04d}.png"), f)
    n["i"] += 1
    return True


def home(win):
    while win.nav.get_navigation_stack().get_n_items() > 1:
        win.nav.pop()


def typer(win, text):
    def go():
        win.search.set_text("")
        for k, ch in enumerate(text):
            GLib.timeout_add(90 * k, lambda c=text[:k + 1]: win.search.set_text(c) and False)
    return go


def recipe(win, rid):
    return lambda: win.open_recipe(next(r for r in core.RECIPES if r.id == rid))


def run(a):
    Adw.StyleManager.get_default().set_color_scheme(Adw.ColorScheme.FORCE_DARK)
    win = app.Window(a)
    win.set_default_size(W, H)
    win.present()
    # (seconds from start, what happens)
    plan = [(1.5, typer(win, "no sound")), (3.4, recipe(win, "sound")), (7.4, lambda: home(win)),
            (7.5, lambda: win.search.set_text("")), (8.6, recipe(win, "games")), (12.6, lambda: home(win)),
            (13.6, win.open_all)]
    for t, fn in plan:
        GLib.timeout_add(int(t * 1000), lambda f=fn: (f(), False)[1])
    GLib.timeout_add(1200, lambda: GLib.timeout_add(1000 // FPS, grab, win) and False)
    GLib.timeout_add(24000, lambda: a.quit() or False)


a = app.App()
a.set_flags(a.get_flags() | Gio.ApplicationFlags.NON_UNIQUE)
a.do_activate = lambda: None
a.connect("activate", run)
a.run([sys.argv[0]])
os.makedirs(os.path.dirname(OUT), exist_ok=True)
vf = f"fps={FPS},scale=800:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=128:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle"
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(frames, "%04d.png"),
                "-vf", vf, "-loop", "0", OUT], check=True)
shutil.rmtree(frames)
print("saved", OUT, os.path.getsize(OUT) // 1024, "KB")
