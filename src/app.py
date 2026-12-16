#!/usr/bin/env python3
"""Fix-it app for Linux beginners (working title).

    app.py              open the window
    app.py --check ID   run one recipe in the terminal (sound, controller, slow)
    app.py --list       list recipes"""
import os, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from i18n import _
import core
import recipes  # noqa: F401

APP_ID = "io.github.dazfasta.FixApp"
APP_NAME = "FixApp"          # working title – rename later
ICONS = {core.OK: "emblem-ok-symbolic", core.WARN: "dialog-warning-symbolic",
         core.FAIL: "dialog-error-symbolic", core.INFO: "dialog-information-symbolic"}


def cli(argv):
    if "--list" in argv:
        for r in core.RECIPES:
            print(f"{r.id:12} {r.title} – {r.subtitle}")
        return 0
    rid = argv[argv.index("--check") + 1]
    rec = next((r for r in core.RECIPES if r.id == rid), None)
    if not rec:
        print("unknown recipe", rid)
        return 2
    mark = {core.OK: "✔", core.WARN: "!", core.FAIL: "✖", core.INFO: "i"}
    for res in rec.run():
        print(f" {mark[res.status]} {res.title}")
        if res.detail:
            print(f"     {res.detail}")
        if res.fix:
            print(f"     [{res.fix.label}] {'(admin) ' if res.fix.root else ''}{' '.join(res.fix.cmd)}")
    return 0


if __name__ == "__main__" and ("--check" in sys.argv or "--list" in sys.argv):
    sys.exit(cli(sys.argv))

import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, GLib, Gtk


class Window(Adw.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title=APP_NAME, default_width=900, default_height=680)
        self.nav = Adw.NavigationView()
        self.set_content(self.nav)
        self.nav.add(self.home_page())

    # ---------- home: search + problem cards ----------
    def home_page(self):
        tv = Adw.ToolbarView()
        tv.add_top_bar(Adw.HeaderBar())
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18,
                      margin_top=24, margin_bottom=24, margin_start=32, margin_end=32)
        title = Gtk.Label(label=_("What's wrong?"), xalign=0, css_classes=["title-1"])
        sub = Gtk.Label(label=_("Pick a problem. The app checks your computer and shows "
                                "what to do – no terminal needed."),
                        xalign=0, wrap=True, css_classes=["dim-label"])
        self.search = Gtk.SearchEntry(placeholder_text=_("Describe it, e.g. \"no sound in Discord\"…"))
        self.search.connect("search-changed", lambda *_a: self.flow.invalidate_filter())
        self.flow = Gtk.FlowBox(selection_mode=Gtk.SelectionMode.NONE, homogeneous=True,
                                max_children_per_line=4, min_children_per_line=2,
                                column_spacing=12, row_spacing=12)
        self.flow.set_filter_func(self.match)
        for r in core.RECIPES:
            self.flow.append(self.card(r))
        allbtn = Gtk.Button(label=_("Check everything"), halign=Gtk.Align.START,
                            css_classes=["suggested-action", "pill"])
        allbtn.connect("clicked", lambda _b: self.open_all())
        for w in (title, sub, allbtn, self.search, self.flow):
            box.append(w)
        clamp = Adw.Clamp(maximum_size=1000, child=box)
        tv.set_content(Gtk.ScrolledWindow(child=clamp, vexpand=True))
        return Adw.NavigationPage(title=APP_NAME, child=tv)

    def card(self, r):
        btn = Gtk.Button(css_classes=["card", "flat"])
        b = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4,
                    margin_top=16, margin_bottom=16, margin_start=10, margin_end=10)
        b.append(Gtk.Image(icon_name=r.icon, pixel_size=32, css_classes=["accent"]))
        b.append(Gtk.Label(label=r.title, css_classes=["heading"], wrap=True))
        b.append(Gtk.Label(label=r.subtitle, css_classes=["caption", "dim-label"], wrap=True,
                           justify=Gtk.Justification.CENTER))
        btn.set_child(b)
        btn.recipe = r
        btn.connect("clicked", lambda _b: self.open_recipe(r))
        return btn

    def match(self, child):
        q = self.search.get_text().lower().strip()
        if not q:
            return True
        r = child.get_child().recipe
        hay = " ".join([r.title, r.subtitle] + r.keywords).lower()
        return any(w in hay for w in q.split() if len(w) > 2)

    # ---------- check everything: only show what's wrong ----------
    def open_all(self):
        tv = Adw.ToolbarView()
        tv.add_top_bar(Adw.HeaderBar())
        page = Adw.PreferencesPage()
        tv.set_content(page)
        self.nav.push(Adw.NavigationPage(title=_("Check everything"), child=tv))
        page._groups = []
        page._all = True
        status = Adw.StatusPage(icon_name="system-search-symbolic", title=_("Checking your computer…"))
        status.set_child(Adw.Spinner(height_request=32))
        tv.set_content(status)

        def work():
            out = [(r, [x for x in r.run() if x.status in (core.FAIL, core.WARN)]) for r in core.RECIPES]
            GLib.idle_add(done, out)

        def done(out):
            bad = [(r, xs) for r, xs in out if xs]
            if not bad:
                tv.set_content(Adw.StatusPage(icon_name="emblem-ok-symbolic", title=_("Everything looks fine"),
                                              description=_("No problems found.")))
                return False
            tv.set_content(page)
            for r, xs in bad:
                grp = Adw.PreferencesGroup(title=r.title)
                for res in xs:
                    grp.add(self.row(res, r, page))
                page.add(grp)
            return False
        threading.Thread(target=work, daemon=True).start()

    # ---------- result page ----------
    def open_recipe(self, r):
        tv = Adw.ToolbarView()
        hb = Adw.HeaderBar()
        again = Gtk.Button(icon_name="view-refresh-symbolic", tooltip_text=_("Check again"))
        hb.pack_end(again)
        tv.add_top_bar(hb)
        page = Adw.PreferencesPage()
        tv.set_content(page)
        nav = Adw.NavigationPage(title=r.title, child=tv)
        again.connect("clicked", lambda _b: self.run(r, page))
        self.nav.push(nav)
        self.run(r, page)

    def run(self, r, page):
        for g in list(getattr(page, "_groups", [])):
            page.remove(g)
        spin = Adw.PreferencesGroup()
        row = Adw.ActionRow(title=_("Checking your computer…"))
        row.add_prefix(Adw.Spinner())
        spin.add(row)
        page.add(spin)
        page._groups = [spin]

        def work():
            res = r.run()
            GLib.idle_add(self.show, r, page, res)
        threading.Thread(target=work, daemon=True).start()

    def show(self, r, page, results):
        for g in page._groups:
            page.remove(g)
        bad = [x for x in results if x.status in (core.FAIL, core.WARN)]
        grp = Adw.PreferencesGroup(
            title=_("Found {} problem(s)").format(len(bad)) if bad else _("Everything looks fine"),
            description=_("Press a button to fix it. Nothing changes until you do.") if any(
                x.fix for x in results) else "")
        order = {core.FAIL: 0, core.WARN: 1, core.INFO: 2, core.OK: 3}
        for res in sorted(results, key=lambda x: order[x.status]):
            grp.add(self.row(res, r, page))
        page.add(grp)
        page._groups = [grp]
        return False

    def row(self, res, r, page):
        row = Adw.ActionRow(title=GLib.markup_escape_text(res.title),
                            subtitle=GLib.markup_escape_text(res.detail))
        row.set_subtitle_lines(0)
        icon = Gtk.Image(icon_name=ICONS[res.status])
        icon.add_css_class({core.OK: "success", core.WARN: "warning",
                            core.FAIL: "error", core.INFO: "dim-label"}[res.status])
        row.add_prefix(icon)
        if res.fix:
            b = Gtk.Button(label=res.fix.label, valign=Gtk.Align.CENTER,
                           css_classes=["suggested-action", "pill"] if res.status == core.FAIL else ["pill"])
            b.connect("clicked", self.do_fix, res.fix, r, page)
            row.add_suffix(b)
        return row

    def do_fix(self, btn, fix, r, page):
        if not fix.confirm:      # harmless: open a website or an app
            threading.Thread(target=core.run_fix, args=(fix,), daemon=True).start()
            return
        cmd = " ".join(fix.cmd)
        body = (fix.explain + "\n\n" if fix.explain else "") + _("Command:") + f"\n{cmd}"
        if fix.root:
            body += "\n\n" + _("This needs your password.")
        d = Adw.AlertDialog(heading=fix.label, body=body)
        d.add_response("cancel", _("Cancel"))
        d.add_response("run", fix.label)
        d.set_response_appearance("run", Adw.ResponseAppearance.SUGGESTED)

        def done(dlg, resp):
            if resp != "run":
                return
            btn.set_sensitive(False)

            def work():
                ok, out = core.run_fix(fix)
                GLib.idle_add(self.after_fix, ok, out, r, page)
            threading.Thread(target=work, daemon=True).start()
        d.connect("response", done)
        d.present(self)

    def after_fix(self, ok, out, r, page):
        if not ok:
            d = Adw.AlertDialog(heading=_("That didn't work"), body=out[-800:] or _("Unknown error"))
            d.add_response("ok", _("OK"))
            d.present(self)
        if getattr(page, "_all", False):
            self.nav.pop()
            self.open_all()
        else:
            self.run(r, page)
        return False


class App(Adw.Application):
    def __init__(self):
        super().__init__(application_id=APP_ID)

    def do_activate(self):
        (self.props.active_window or Window(self)).present()


if __name__ == "__main__":
    sys.exit(App().run(sys.argv))
