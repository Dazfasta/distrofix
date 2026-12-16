#!/usr/bin/env python3
"""Fix-it app for Linux beginners (working title).

    app.py              open the window
    app.py --check ID   run one recipe in the terminal
    app.py --list       list recipes
    app.py --notify     run every check and send a notification if something is wrong"""
import os, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from i18n import _
import core
import recipes  # noqa: F401
import settings

APP_ID = "io.github.dazfasta.FixApp"
APP_NAME = "FixApp"          # working title – rename later
VERSION = "0.1.0"
HERE = os.path.dirname(os.path.abspath(__file__))
ICONS = {core.OK: "emblem-ok-symbolic", core.WARN: "dialog-warning-symbolic",
         core.FAIL: "dialog-error-symbolic", core.INFO: "dialog-information-symbolic"}
# colour of each card's icon tile
COLORS = {"yesterday": "blue", "games": "purple", "anticheat": "red", "sound": "orange",
          "network": "teal", "controller": "purple", "drivers": "green", "windows": "blue",
          "sleep": "slate", "security": "green", "slow": "yellow"}


def problems():
    return [(r, [x for x in r.run() if x.status in (core.FAIL, core.WARN)]) for r in core.RECIPES]


def cli(argv):
    if "--list" in argv:
        for r in core.RECIPES:
            print(f"{r.id:12} {r.title} – {r.subtitle}")
        return 0
    if "--notify" in argv:
        bad = [(r, xs) for r, xs in problems() if any(x.status == core.FAIL for x in xs)]
        if bad:
            n = sum(len(xs) for _r, xs in bad)
            core.sh(["notify-send", "-a", APP_NAME, "-i", "system-run-symbolic",
                     _("{} problem(s) found").format(n),
                     ", ".join(r.title for r, _x in bad) + "\n" + _("Open {} to fix them.").format(APP_NAME)])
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


if __name__ == "__main__" and any(a in sys.argv for a in ("--check", "--list", "--notify")):
    sys.exit(cli(sys.argv))

import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, Gio, GLib, Gtk

CSS = """
.tile { border-radius: 14px; padding: 10px; }
.tile.blue   { background: alpha(@blue_3, .18);   color: @blue_3; }
.tile.purple { background: alpha(@purple_3, .18); color: @purple_3; }
.tile.red    { background: alpha(@red_3, .18);    color: @red_3; }
.tile.orange { background: alpha(@orange_3, .18); color: @orange_3; }
.tile.teal   { background: alpha(#2ec27e, .18);   color: #26a269; }
.tile.green  { background: alpha(@green_4, .18);  color: @green_4; }
.tile.yellow { background: alpha(@yellow_4, .22); color: @yellow_5; }
.tile.slate  { background: alpha(@light_5, .25);  color: @dark_1; }
.problem-card { padding: 4px; }
.problem-card:hover { background: alpha(@accent_bg_color, .08); }
.hero { font-size: 28px; font-weight: 800; }
"""


def apply_theme(name):
    sm = Adw.StyleManager.get_default()
    sm.set_color_scheme({"light": Adw.ColorScheme.FORCE_LIGHT, "dark": Adw.ColorScheme.FORCE_DARK}
                        .get(name, Adw.ColorScheme.DEFAULT))


class ProgressDialog(Adw.Dialog):
    """Shows a running fix: progress bar, current step and the full log."""
    def __init__(self, title):
        super().__init__(title=title, content_width=480)
        tv = Adw.ToolbarView()
        tv.add_top_bar(Adw.HeaderBar(show_end_title_buttons=False))
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12,
                      margin_top=12, margin_bottom=18, margin_start=18, margin_end=18)
        self.label = Gtk.Label(label=_("Starting…"), xalign=0, ellipsize=3, css_classes=["dim-label"])
        self.bar = Gtk.ProgressBar(show_text=True)
        self.bar.set_pulse_step(0.08)
        self.buf = Gtk.TextBuffer()
        view = Gtk.TextView(buffer=self.buf, editable=False, monospace=True, cursor_visible=False,
                            wrap_mode=Gtk.WrapMode.WORD_CHAR, top_margin=6, left_margin=6)
        scroll = Gtk.ScrolledWindow(child=view, min_content_height=160)
        self.exp = Gtk.Expander(label=_("Details"), child=scroll)
        self.close_btn = Gtk.Button(label=_("Close"), sensitive=False, halign=Gtk.Align.END,
                                    css_classes=["pill"])
        self.close_btn.connect("clicked", lambda _b: self.close())
        for w in (self.bar, self.label, self.exp, self.close_btn):
            box.append(w)
        tv.set_content(box)
        self.set_child(tv)
        self.set_can_close(False)
        self._pulse = GLib.timeout_add(120, self._tick)
        self._known = False

    def _tick(self):
        if not self._known:
            self.bar.pulse()
        return True

    def update(self, frac, line):
        if frac is not None:
            self._known = True
            self.bar.set_fraction(frac)
            self.bar.set_text(f"{round(frac * 100)} %")
        if line:
            self.label.set_label(line)
            self.buf.insert(self.buf.get_end_iter(), line + "\n")
        return False

    def finish(self, ok, out):
        GLib.source_remove(self._pulse)
        self._known = True
        self.bar.set_fraction(1 if ok else self.bar.get_fraction())
        self.bar.set_text(_("Done") if ok else _("Failed"))
        self.label.set_label(_("Finished.") if ok else (out.strip().splitlines() or [_("Unknown error")])[-1])
        if not ok:
            self.bar.add_css_class("error")
            self.exp.set_expanded(True)
        self.close_btn.set_sensitive(True)
        self.close_btn.add_css_class("suggested-action")
        self.set_can_close(True)
        return False


class Window(Adw.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title=APP_NAME, default_width=960, default_height=720)
        self.toast = Adw.ToastOverlay()
        self.nav = Adw.NavigationView()
        self.toast.set_child(self.nav)
        self.set_content(self.toast)
        self.nav.add(self.home_page())

    # ---------- home ----------
    def home_page(self):
        tv = Adw.ToolbarView()
        hb = Adw.HeaderBar()
        menu = Gio.Menu()
        menu.append(_("Settings"), "app.settings")
        menu.append(_("About {}").format(APP_NAME), "app.about")
        hb.pack_end(Gtk.MenuButton(icon_name="open-menu-symbolic", menu_model=menu, tooltip_text=_("Menu")))
        tv.add_top_bar(hb)

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16,
                      margin_top=18, margin_bottom=32, margin_start=32, margin_end=32)
        head = Gtk.Box(spacing=16)
        texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4, hexpand=True, valign=Gtk.Align.CENTER)
        texts.append(Gtk.Label(label=_("What's wrong?"), xalign=0, css_classes=["hero"]))
        texts.append(Gtk.Label(label=_("Pick a problem. The app checks your computer and shows "
                                       "what to do – no terminal needed."),
                               xalign=0, wrap=True, css_classes=["dim-label"]))
        allbtn = Gtk.Button(valign=Gtk.Align.CENTER, css_classes=["suggested-action", "pill"])
        allbtn.set_child(Adw.ButtonContent(icon_name="system-search-symbolic", label=_("Check everything")))
        allbtn.connect("clicked", lambda _b: self.open_all())
        head.append(texts)
        head.append(allbtn)

        self.search = Gtk.SearchEntry(placeholder_text=_("Describe it, e.g. \"no sound in Discord\"…"))
        self.search.connect("search-changed", lambda *_a: self.flow.invalidate_filter())
        self.flow = Gtk.FlowBox(selection_mode=Gtk.SelectionMode.NONE, homogeneous=True,
                                max_children_per_line=4, min_children_per_line=2,
                                column_spacing=12, row_spacing=12)
        self.flow.set_filter_func(self.match)
        for r in core.RECIPES:
            self.flow.append(self.card(r))
        for w in (head, self.search, self.flow):
            box.append(w)
        tv.set_content(Gtk.ScrolledWindow(child=Adw.Clamp(maximum_size=1040, child=box), vexpand=True))
        return Adw.NavigationPage(title=APP_NAME, child=tv)

    def card(self, r):
        btn = Gtk.Button(css_classes=["card", "problem-card"])
        b = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8,
                    margin_top=18, margin_bottom=16, margin_start=10, margin_end=10)
        tile = Gtk.Box(halign=Gtk.Align.CENTER, css_classes=["tile", COLORS.get(r.id, "blue")])
        tile.append(Gtk.Image(icon_name=r.icon, pixel_size=28))
        b.append(tile)
        b.append(Gtk.Label(label=r.title, css_classes=["heading"], wrap=True, justify=Gtk.Justification.CENTER))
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

    # ---------- check everything: only what's wrong ----------
    def open_all(self):
        tv = Adw.ToolbarView()
        tv.add_top_bar(Adw.HeaderBar())
        status = Adw.StatusPage(icon_name="system-search-symbolic", title=_("Checking your computer…"),
                                description=_("This takes a few seconds."))
        status.set_child(Adw.Spinner(height_request=32))
        tv.set_content(status)
        self.nav.push(Adw.NavigationPage(title=_("Check everything"), child=tv, tag="all"))

        def done(out):
            bad = [(r, xs) for r, xs in out if xs]
            if not bad:
                tv.set_content(Adw.StatusPage(icon_name="emblem-ok-symbolic", title=_("Everything looks fine"),
                                              description=_("No problems found.")))
                return False
            page = Adw.PreferencesPage()
            page._all = True
            n = sum(len(xs) for _r, xs in bad)
            page.add(self.summary(n))
            for r, xs in bad:
                grp = Adw.PreferencesGroup(title=r.title)
                for res in xs:
                    grp.add(self.row(res, r, page))
                page.add(grp)
            tv.set_content(page)
            return False
        threading.Thread(target=lambda: GLib.idle_add(done, problems()), daemon=True).start()

    def summary(self, n):
        g = Adw.PreferencesGroup()
        g.add(Adw.Banner(title=_("Found {} problem(s)").format(n) + " – " +
                         _("press a button to fix it. Nothing changes until you do."), revealed=True))
        return g

    # ---------- one problem ----------
    def open_recipe(self, r):
        tv = Adw.ToolbarView()
        hb = Adw.HeaderBar()
        again = Gtk.Button(icon_name="view-refresh-symbolic", tooltip_text=_("Check again"))
        hb.pack_end(again)
        tv.add_top_bar(hb)
        page = Adw.PreferencesPage()
        tv.set_content(page)
        again.connect("clicked", lambda _b: self.run(r, page))
        self.nav.push(Adw.NavigationPage(title=r.title, child=tv))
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
        threading.Thread(target=lambda: GLib.idle_add(self.show, r, page, r.run()), daemon=True).start()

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

    # ---------- running a fix ----------
    def do_fix(self, btn, fix, r, page):
        if not fix.confirm:      # harmless: open a website or an app
            threading.Thread(target=core.run_fix, args=(fix,), daemon=True).start()
            return
        body = (fix.explain + "\n\n" if fix.explain else "") + _("Command:") + "\n" + " ".join(fix.cmd)
        if fix.root:
            body += "\n\n" + _("This needs your password.")
        d = Adw.AlertDialog(heading=fix.label, body=body)
        d.add_response("cancel", _("Cancel"))
        d.add_response("run", fix.label)
        d.set_response_appearance("run", Adw.ResponseAppearance.SUGGESTED)
        d.connect("response", lambda _d, resp: resp == "run" and self.start_fix(fix, r, page))
        d.present(self)

    def start_fix(self, fix, r, page):
        dlg = ProgressDialog(fix.label)
        dlg.connect("closed", lambda *_a: self.refresh(r, page))
        dlg.present(self)

        def work():
            ok, out = core.run_fix_stream(fix, lambda f, l: GLib.idle_add(dlg.update, f, l))
            GLib.idle_add(dlg.finish, ok, out)
            GLib.idle_add(self.toast.add_toast, Adw.Toast(title=_("Fixed") if ok else _("That didn't work")))
        threading.Thread(target=work, daemon=True).start()

    def refresh(self, r, page):
        if getattr(page, "_all", False):
            self.nav.pop()
            self.open_all()
        else:
            self.run(r, page)


class App(Adw.Application):
    def __init__(self):
        super().__init__(application_id=APP_ID)
        for name, cb in (("settings", self.on_settings), ("about", self.on_about)):
            a = Gio.SimpleAction.new(name, None)
            a.connect("activate", cb)
            self.add_action(a)
        self.set_accels_for_action("app.settings", ["<Control>comma"])

    def do_startup(self):
        Adw.Application.do_startup(self)
        css = Gtk.CssProvider()
        css.load_from_string(CSS)
        Gtk.StyleContext.add_provider_for_display(Gdk.Display.get_default(), css,
                                                  Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        Gtk.IconTheme.get_for_display(Gdk.Display.get_default()).add_search_path(
            os.path.join(HERE, "..", "data", "icons"))
        apply_theme(settings.load()["theme"])

    def do_activate(self):
        (self.props.active_window or Window(self)).present()

    # ---------- settings ----------
    def on_settings(self, *_a):
        s = settings.load()
        win = self.props.active_window
        dlg = Adw.PreferencesDialog(title=_("Settings"))
        page = Adw.PreferencesPage(title=_("General"), icon_name="emblem-system-symbolic")
        dlg.add(page)

        look = Adw.PreferencesGroup(title=_("Appearance"))
        themes = [("system", _("Follow system")), ("light", _("Light")), ("dark", _("Dark"))]
        theme = Adw.ComboRow(title=_("Style"), model=Gtk.StringList.new([t for _k, t in themes]))
        theme.set_selected([k for k, _t in themes].index(s["theme"]))

        def on_theme(row, _p):
            s["theme"] = themes[row.get_selected()][0]
            settings.save(s)
            apply_theme(s["theme"])
        theme.connect("notify::selected", on_theme)
        look.add(theme)

        langs = [("system", _("Follow system")), ("en", "English"), ("sv", "Svenska")]
        lang = Adw.ComboRow(title=_("Language"), model=Gtk.StringList.new([t for _k, t in langs]))
        lang.set_selected([k for k, _t in langs].index(s.get("language", "system")))

        def on_lang(row, _p):
            s["language"] = langs[row.get_selected()][0]
            settings.save(s)
            t = Adw.Toast(title=_("Restart the app to change language"), button_label=_("Restart"))
            t.connect("button-clicked", lambda *_x: os.execv(sys.executable, [sys.executable] + sys.argv))
            dlg.add_toast(t)
        lang.connect("notify::selected", on_lang)
        look.add(lang)
        page.add(look)

        bg = Adw.PreferencesGroup(title=_("Background check"),
                                  description=_("Once a day the app checks your computer quietly and "
                                                "sends a notification only if something is wrong."))
        sw = Adw.SwitchRow(title=_("Check every day"), active=s["background"])

        def on_bg(row, _p):
            s["background"] = row.get_active()
            settings.save(s)
            threading.Thread(target=settings.set_background, args=(s["background"],), daemon=True).start()
        sw.connect("notify::active", on_bg)
        bg.add(sw)
        page.add(bg)
        dlg.present(win)

    def on_about(self, *_a):
        Adw.AboutDialog(application_name=APP_NAME, application_icon=APP_ID, version=VERSION,
                        developer_name="Dazfasta", license_type=Gtk.License.GPL_3_0,
                        website="https://github.com/Dazfasta",
                        comments=_("Fixes common Linux problems with one click.")).present(self.props.active_window)


if __name__ == "__main__":
    sys.exit(App().run(sys.argv))
