#!/usr/bin/env python3
"""Render README screenshots of the real app: python3 tools/screenshots.py"""
import os, sys
os.environ.setdefault("DISTROFIX_LANG", "en")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
OUT = os.path.join(HERE, "..", "screenshots")
import app  # noqa: E402
import core  # noqa: E402
from gi.repository import Adw, Gdk, Gio, GLib, Graphene, Gtk  # noqa: E402

PAGES = [("home", None), ("setup", "setup"), ("sound", "sound"), ("games", "games"), ("anticheat", "anticheat"),
         ("check", "*")]


def shot(win, name):
    w, h = win.get_width(), win.get_height()
    snap = Gtk.Snapshot()
    bg = Gdk.RGBA()
    bg.parse("#222226")          # libadwaita dark window background
    snap.append_color(bg, Graphene.Rect().init(0, 0, w, h))
    Gtk.WidgetPaintable(widget=win.get_child()).snapshot(snap, w, h)
    tex = win.get_renderer().render_texture(snap.to_node(), Graphene.Rect().init(0, 0, w, h))
    tex.save_to_png(os.path.join(OUT, name + ".png"))
    print("saved", name)


def run(a):
    Adw.StyleManager.get_default().set_color_scheme(Adw.ColorScheme.FORCE_DARK)
    win = app.Window(a)
    win.set_default_size(1000, 760)
    win.present()
    steps = list(PAGES)

    def step():
        if not steps:
            a.quit()
            return False
        name, rid = steps.pop(0)
        while win.nav.get_navigation_stack().get_n_items() > 1:
            win.nav.pop()
        win.set_focus(None)
        wait = 1500
        if rid == "*":
            win.open_all()
            wait = 30000
        elif rid:
            win.open_recipe(next(r for r in core.RECIPES if r.id == rid))
            wait = 6000
        GLib.timeout_add(wait, lambda: (shot(win, name), GLib.idle_add(step)) and False)
        return False
    GLib.idle_add(step)


a = app.App()
a.set_flags(a.get_flags() | Gio.ApplicationFlags.NON_UNIQUE)   # the real app may already be running
a.do_activate = lambda: None
a.connect("activate", run)
a.run([sys.argv[0]])
