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
import updater
import report

def spinner(**kw):
    """Adw.Spinner needs libadwaita 1.6 – fall back to Gtk.Spinner on older distros (Ubuntu 24.04)."""
    return Adw.Spinner(**kw) if hasattr(Adw, "Spinner") else Gtk.Spinner(spinning=True, **kw)


FEEDBACK_URL = "https://docs.google.com/forms/d/e/1FAIpQLSe7X_HzXuIap6lzgyjodCYf02c7m1qS-5pnpk7knbPGpCjZXg/formResponse"   # the shared inbox
FEEDBACK_FIELDS = ('entry.508560297', 'entry.200887520', 'entry.988882601')     # text, contact, app + system
DONATE_URL = "https://ko-fi.com/dazfasta"                 # e.g. GitHub Sponsors / Ko-fi – the Donate button appears when this is set
APP_ID = "io.github.dazfasta.Distrofix"
APP_NAME = "Distrofix"
VERSION = "0.2.2"
HERE = os.path.dirname(os.path.abspath(__file__))
ICONS = {core.OK: "object-select-symbolic", core.WARN: "dialog-warning-symbolic",
         core.FAIL: "dialog-error-symbolic", core.INFO: "dialog-information-symbolic"}
# colour of each card's icon tile
COLORS = {"setup": "yellow", "yesterday": "blue", "games": "purple", "anticheat": "red", "sound": "orange",
          "network": "teal", "controller": "purple", "drivers": "green", "windows": "blue",
          "sleep": "slate", "security": "green", "slow": "orange"}


def problems():
    return [(r, [x for x in r.run() if x.status in (core.FAIL, core.WARN) and not x.asked]) for r in core.RECIPES]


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

# Draw with the CPU (cairo) unless you choose otherwise: for a small, mostly still window it is just as
# smooth, and it saves ~250 MB of memory that the GPU driver otherwise maps into the app.
os.environ.setdefault("GSK_RENDERER", "cairo")
import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, Gio, GLib, Gtk, Pango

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


def send_feedback(text, contact, info):
    """Posts the text to the inbox. Raises if it didn't get through."""
    import urllib.parse, urllib.request
    data = urllib.parse.urlencode(dict(zip(FEEDBACK_FIELDS, (text, contact, info)))).encode()
    with urllib.request.urlopen(urllib.request.Request(FEEDBACK_URL, data, {"User-Agent": "Distrofix"}), timeout=20) as r:
        if r.status != 200:
            raise OSError(r.status)


def feedback_dialog(parent, title, extra="", sent=None):
    """Write and send, right here - no account needed. Everything that is sent along is shown in the window."""
    try:
        with open("/etc/os-release") as f:
            name = next(x.split("=", 1)[1].strip().strip('"') for x in f if x.startswith("PRETTY_NAME="))
    except (OSError, StopIteration):
        name = "Linux"
    info = f"Distrofix {VERSION} · {name} · {os.environ.get('XDG_CURRENT_DESKTOP', '?')}"
    d = Adw.Dialog(title=title, content_width=460)
    tv = Adw.ToolbarView()
    tv.add_top_bar(Adw.HeaderBar())
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12, margin_start=18, margin_end=18, margin_top=6, margin_bottom=18)
    box.append(Gtk.Label(label=_("What is good, what is wrong, or what do you miss?"), wrap=True, xalign=0))
    text = Gtk.TextView(wrap_mode=Gtk.WrapMode.WORD_CHAR, top_margin=10, bottom_margin=10, left_margin=10, right_margin=10,
                        accepts_tab=False)
    box.append(Gtk.ScrolledWindow(child=text, height_request=130, css_classes=["card"], overflow=Gtk.Overflow.HIDDEN))
    contact = Gtk.Entry(placeholder_text=_("Email or Discord, if you want an answer (optional)"))
    box.append(contact)
    box.append(Gtk.Label(label=_("Also sent: {}").format(info), wrap=True, xalign=0, css_classes=["dim-label", "caption"]))
    if extra:
        more = Gtk.Label(label=extra, wrap=True, wrap_mode=Pango.WrapMode.WORD_CHAR, xalign=0, yalign=0, selectable=True,
                         focusable=False, css_classes=["dim-label", "caption"], margin_start=10, margin_end=10, margin_top=8,
                         margin_bottom=8)
        box.append(Gtk.ScrolledWindow(child=more, height_request=120, hscrollbar_policy=Gtk.PolicyType.NEVER, css_classes=["card"]))
    err = Gtk.Label(wrap=True, xalign=0, css_classes=["error"], visible=False)
    box.append(err)
    send = Gtk.Button(label=_("Send"), css_classes=["suggested-action", "pill"], halign=Gtk.Align.CENTER, sensitive=False)
    box.append(send)
    tv.set_content(box)
    d.set_child(tv)
    buf = text.get_buffer()

    def written():
        return buf.get_text(buf.get_start_iter(), buf.get_end_iter(), False).strip()
    buf.connect("changed", lambda *_a: send.set_sensitive(bool(written())))

    def done(ok):
        if ok:
            d.close()
            if sent:
                sent(_("Thank you! Your feedback has been sent"))
        else:
            err.set_label(_("Couldn't send – check your internet connection"))
            err.set_visible(True)
            send.set_sensitive(True)
        return False

    def go(_b):
        send.set_sensitive(False)
        err.set_visible(False)
        msg, who = written()[:5000] + ("\n\n" + extra if extra else ""), contact.get_text().strip()[:200]

        def work():
            try:
                send_feedback(msg, who, info)
                ok = True
            except Exception:
                ok = False
            GLib.idle_add(done, ok)
        threading.Thread(target=work, daemon=True).start()
    send.connect("clicked", go)
    d.present(parent)
    text.grab_focus()
    return d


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


class BiosWizard(Adw.Dialog):
    """Download the new BIOS, put it on a USB stick, restart into the BIOS – all in the app."""
    def __init__(self, win):
        import bios
        self.bios, self.win, self.file = bios, win, None
        super().__init__(title=_("Update BIOS"), content_width=520, content_height=560)
        self.nav = Adw.NavigationView()
        self.set_child(self.nav)
        self.info = bios.fetch_latest() or {}
        self.nav.add(self.page_download())

    def _page(self, title, icon, heading, text):
        tv = Adw.ToolbarView()
        tv.add_top_bar(Adw.HeaderBar())
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14,
                      margin_top=6, margin_bottom=24, margin_start=24, margin_end=24)
        box.append(Gtk.Image(icon_name=icon, pixel_size=56, css_classes=["accent"]))
        box.append(Gtk.Label(label=heading, css_classes=["title-2"], wrap=True, justify=Gtk.Justification.CENTER))
        lbl = Gtk.Label(label=text, wrap=True, justify=Gtk.Justification.CENTER, css_classes=["dim-label"])
        box.append(lbl)
        tv.set_content(Gtk.ScrolledWindow(child=box, vexpand=True))
        return Adw.NavigationPage(title=title, child=tv), box, lbl

    # step 1 – download
    def page_download(self):
        b = self.bios.board()
        page, box, lbl = self._page(_("Download"), "folder-download-symbolic",
                                    _("BIOS {} → {}").format(b["version"], self.info.get("version", "?")),
                                    self.info.get("notes", ""))
        self.bar = Gtk.ProgressBar(show_text=True)
        self.bar.set_text(_("Ready to download {}").format(self.info.get("size", "")))
        box.append(self.bar)
        btn = Gtk.Button(label=_("Download"), halign=Gtk.Align.CENTER, css_classes=["suggested-action", "pill"])
        box.append(btn)

        def go(_b):
            btn.set_sensitive(False)

            def work():
                try:
                    path = self.bios.download(self.info, lambda f, t: GLib.idle_add(self._dl, f, t))
                    GLib.idle_add(self._downloaded, path)
                except Exception as e:
                    GLib.idle_add(self._fail, str(e), btn)
            threading.Thread(target=work, daemon=True).start()
        btn.connect("clicked", go)
        return page

    def _dl(self, frac, text):
        if frac is None:
            self.bar.pulse()
        else:
            self.bar.set_fraction(frac)
        self.bar.set_text(_("Downloading… {}").format(text))
        return False

    def _fail(self, msg, btn):
        self.bar.add_css_class("error")
        self.bar.set_text(_("Failed: {}").format(msg))
        btn.set_sensitive(True)
        btn.set_label(_("Try again"))
        return False

    def _downloaded(self, path):
        self.file = path
        self.bar.set_fraction(1)
        self.bar.set_text(_("Downloaded and verified ✓"))
        self.nav.push(self.page_usb())
        return False

    # step 2 – USB stick
    def page_usb(self):
        page, box, lbl = self._page(_("USB stick"), "drive-removable-media-symbolic",
                                    _("Plug in a USB stick"),
                                    _("The BIOS file goes on a USB stick. Any small stick works."))
        self.list = Gtk.ListBox(css_classes=["boxed-list"], selection_mode=Gtk.SelectionMode.NONE)
        box.append(self.list)
        self.usb_bar = Gtk.ProgressBar(visible=False)
        box.append(self.usb_bar)
        self._sticks = None
        self._poll = GLib.timeout_add_seconds(2, self._refresh_usb)
        self._refresh_usb()
        page.connect("hidden", lambda *_a: GLib.source_remove(self._poll) if self._poll else None)
        return page

    def _refresh_usb(self):
        sticks = self.bios.usb_sticks()
        key = [(s["path"], s["fs"], s["mount"]) for s in sticks]
        if key == self._sticks:
            return True
        self._sticks = key
        while (row := self.list.get_row_at_index(0)) is not None:
            self.list.remove(row)
        if not sticks:
            w = Adw.ActionRow(title=_("Waiting for a USB stick…"))
            w.add_prefix(spinner())
            self.list.append(w)
        for st in sticks:
            row = Adw.ActionRow(title=f"{st['model']} – {st['label'] or st['path']}",
                                subtitle=f"{core.human(st['size'])} · {st['fs'] or _('not formatted')}")
            if st["fs"] == "vfat":
                b = Gtk.Button(label=_("Use this"), valign=Gtk.Align.CENTER, css_classes=["suggested-action", "pill"])
                b.connect("clicked", lambda _b, st=st: self._copy(st))
            else:
                b = Gtk.Button(label=_("Format and use"), valign=Gtk.Align.CENTER, css_classes=["destructive-action", "pill"])
                b.connect("clicked", lambda _b, st=st: self._ask_format(st))
            row.add_suffix(b)
            self.list.append(row)
        return True

    def _ask_format(self, st):
        d = Adw.AlertDialog(heading=_("Erase {}?").format(st["model"]),
                            body=_("Everything on this USB stick ({}) will be deleted so the BIOS can read it.")
                            .format(core.human(st["size"])))
        d.add_response("cancel", _("Cancel"))
        d.add_response("go", _("Erase and use"))
        d.set_response_appearance("go", Adw.ResponseAppearance.DESTRUCTIVE)
        d.connect("response", lambda _d, r: r == "go" and self._copy(st, fmt=True))
        d.present(self)

    def _copy(self, st, fmt=False):
        self.list.set_sensitive(False)
        self.usb_bar.set_visible(True)
        self.usb_bar.set_show_text(True)
        pulse = GLib.timeout_add(120, lambda: (self.usb_bar.pulse(), True)[1])
        self.usb_bar.set_text(_("Formatting…") if fmt else _("Copying…"))

        def work():
            try:
                if fmt:
                    self.bios.format_fat32(st)
                    GLib.idle_add(self.usb_bar.set_text, _("Copying…"))
                    st2 = next((x for x in self.bios.usb_sticks() if x["path"] == st["path"]), st)
                else:
                    st2 = st
                self.bios.copy_to_usb(self.file, st2)
                GLib.idle_add(done, None)
            except Exception as e:
                GLib.idle_add(done, str(e))

        def done(err):
            GLib.source_remove(pulse)
            if err:
                self.usb_bar.set_text(_("Failed: {}").format(err))
                self.usb_bar.add_css_class("error")
                self.list.set_sensitive(True)
            else:
                self.usb_bar.set_fraction(1)
                self.usb_bar.set_text(_("Done ✓"))
                if self._poll:
                    GLib.source_remove(self._poll)
                    self._poll = None
                self.nav.push(self.page_finish())
            return False
        threading.Thread(target=work, daemon=True).start()

    # step 3 – restart into BIOS
    def page_finish(self):
        name = os.path.basename(self.file)
        page, box, lbl = self._page(_("Install"), "object-select-symbolic", _("Ready to install"),
                                    _("Leave the USB stick in. Press the button – the computer restarts straight "
                                      "into the BIOS. There: Tool → EZ Flash → pick {}.\n\n"
                                      "Don't turn the computer off while it flashes (about 3 minutes).").format(name))
        btn = Gtk.Button(label=_("Restart into BIOS"), halign=Gtk.Align.CENTER, css_classes=["suggested-action", "pill"])

        def ask(_b):
            d = Adw.AlertDialog(heading=_("Restart now?"), body=_("Save your work first. Open programs will close."))
            d.add_response("cancel", _("Cancel"))
            d.add_response("go", _("Restart"))
            d.set_response_appearance("go", Adw.ResponseAppearance.SUGGESTED)
            d.connect("response", lambda _d, r: r == "go" and core.sh(["systemctl", "reboot", "--firmware-setup"]))
            d.present(self)
        btn.connect("clicked", ask)
        box.append(btn)
        later = Gtk.Button(label=_("I'll do it later"), halign=Gtk.Align.CENTER, css_classes=["flat"])
        later.connect("clicked", lambda _b: self.close())
        box.append(later)
        return page


class Window(Adw.ApplicationWindow):
    def __init__(self, app):
        st = settings.load()
        super().__init__(application=app, title=APP_NAME, default_width=st["width"],
                         default_height=st["height"], maximized=st["maximized"])
        self.connect("close-request", self.save_size)
        self.toast = Adw.ToastOverlay()
        self.nav = Adw.NavigationView()
        self.toast.set_child(self.nav)
        self.set_content(self.toast)
        self.nav.add(self.home_page())

    # ---------- updates ----------
    def show_update(self, ver):
        if ver:
            self.new_ver = ver
            self.upd_banner.set_title(_("Distrofix {} is available").format(ver))
            if updater.can_update():
                self.upd_banner.set_button_label(_("Update"))
                self.upd_banner.set_tooltip_text(_("Downloads and installs the new version. Your settings are kept."))
            self.upd_banner.set_revealed(True)
        return False

    def start_update(self):
        self.upd_banner.set_revealed(False)
        d = Adw.AlertDialog(heading=_("Updating Distrofix…"))
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        lbl = Gtk.Label(label=_("Downloading…"), css_classes=["dim-label"])
        bar = Gtk.ProgressBar()
        box.append(lbl)
        box.append(bar)
        d.set_extra_child(box)
        d.set_can_close(False)
        d.present(self)

        def prog(frac, step):
            def ui():
                lbl.set_label(_("Downloading…") if step == "download" else _("Installing…"))
                bar.set_fraction(frac) if frac is not None else bar.pulse()
                return False
            GLib.idle_add(ui)

        def done(ok):
            if ok:
                updater.restart()
                self.get_application().quit()
            else:
                d.set_heading(_("Update failed"))
                lbl.set_label(_("Nothing was changed. Try again later."))
                bar.set_visible(False)
                d.add_response("close", _("Close"))
                d.set_can_close(True)
            return False
        threading.Thread(target=lambda: GLib.idle_add(done, updater.update(self.new_ver, prog)), daemon=True).start()

    # ---------- home ----------
    def home_page(self):
        tv = Adw.ToolbarView()
        hb = Adw.HeaderBar()
        menu = Gio.Menu()
        menu.append(_("Settings"), "app.settings")
        menu.append(_("About {}").format(APP_NAME), "app.about")
        hb.pack_end(Gtk.MenuButton(icon_name="open-menu-symbolic", menu_model=menu, tooltip_text=_("Menu")))
        tv.add_top_bar(hb)
        self.upd_banner = Adw.Banner(revealed=False)
        self.upd_banner.connect("button-clicked", lambda *_a: self.start_update())
        tv.add_top_bar(self.upd_banner)
        threading.Thread(target=lambda: GLib.idle_add(self.show_update, updater.newer_version(VERSION)),
                         daemon=True).start()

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
        bar = Gtk.ProgressBar(show_text=True, width_request=320, halign=Gtk.Align.CENTER)
        status.set_child(bar)
        tv.set_content(status)
        total = sum(len(r.checks) for r in core.RECIPES)

        def step(done, title):
            bar.set_fraction(done / total)
            bar.set_text(_("Checking: {}").format(title))
            return False
        self.nav.push(Adw.NavigationPage(title=_("Check everything"), child=tv, tag="all"))

        def done(out):
            bad = [(r, xs) for r, xs in out if xs]
            if not bad:
                st = Adw.StatusPage(icon_name="object-select-symbolic", title=_("Everything looks fine"),
                                    description=_("No problems found."))
                b = Gtk.Button(label=_("Report a problem"), halign=Gtk.Align.CENTER, css_classes=["pill"],
                               tooltip_text=_("Something is still wrong? Sends your system info along. "
                                              "You see everything before it is sent."))
                b.connect("clicked", lambda _b: self.open_report(None, []))
                st.set_child(b)
                tv.set_content(st)
                return False
            page = Adw.PreferencesPage()
            page._all = True
            n = sum(len(xs) for _r, xs in bad)
            page.add(self.summary(n))
            for r, xs in bad:
                grp = Adw.PreferencesGroup(title=GLib.markup_escape_text(r.title))
                for res in xs:
                    grp.add(self.row(res, r, page))
                page.add(grp)
            page.add(self.report_group(None, bad))
            tv.set_content(page)
            return False
        def work():
            out, base = [], 0
            for r in core.RECIPES:
                res = r.run(lambda i, n, r=r, b=base: GLib.idle_add(step, b + i, r.title))
                base += len(r.checks)
                out.append((r, [x for x in res if x.status in (core.FAIL, core.WARN) and not x.asked]))
            GLib.idle_add(done, out)
        threading.Thread(target=work, daemon=True).start()

    # ---------- report a problem ----------
    def report_group(self, recipe, results):
        g = Adw.PreferencesGroup()
        sub = _("Sends your system info along. You see everything before it is sent.")
        row = Adw.ActionRow(title=_("Still not working? Report a problem"), subtitle=sub, activatable=True, tooltip_text=sub)
        row.add_prefix(Gtk.Image(icon_name="mail-send-symbolic"))
        row.connect("activated", lambda _r: self.open_report(recipe, results))
        g.add(row)
        return g

    def open_report(self, recipe, results):
        def work():
            extra = report.text(VERSION, recipe, results)   # lspci etc. – off the main thread
            GLib.idle_add(lambda: feedback_dialog(self, _("Report a problem"), extra,
                                                  lambda m: self.toast.add_toast(Adw.Toast(title=m, timeout=4))) and False)
        threading.Thread(target=work, daemon=True).start()

    def summary(self, n):
        g = Adw.PreferencesGroup()
        g.add(Adw.Banner(title=_("Found {} problem(s)").format(n) + " – " +
                         _("press a button to fix it. Nothing changes until you do."), revealed=True))
        return g

    def save_size(self, *_a):
        """Open the window at the same size next time."""
        st = settings.load()
        st["maximized"] = self.is_maximized()
        if not st["maximized"]:
            st["width"], st["height"] = self.get_default_size()
        settings.save(st)
        return False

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
        np = Adw.NavigationPage(title=r.title, child=tv)
        self.nav.push(np)
        self.run(r, page)
        if r.live:
            np.connect("hidden", lambda *_a: setattr(page, "_stop", True))
            GLib.timeout_add(1000, self.live_tick, r, page)

    def live_tick(self, r, page):
        """Update the page in place when something changes (e.g. the volume)."""
        if getattr(page, "_stop", False):
            return False
        if getattr(page, "_key", None) is None or getattr(page, "_busy", False):
            return True
        page._busy = True

        def work():
            fp = r.live()            # one quick look; the full check only runs when something changed
            if fp == getattr(page, "_fp", None):
                GLib.idle_add(done, None)
                return
            page._fp = fp
            GLib.idle_add(done, r.run())

        def done(res):
            page._busy = False
            if res is not None and not getattr(page, "_stop", False) and self.key(res) != page._key:
                self.show(r, page, res)
            return False
        threading.Thread(target=work, daemon=True).start()
        return True

    @staticmethod
    def key(results):
        return [(x.status, x.title, x.detail) for x in results]

    def run(self, r, page):
        page._key = None
        for g in list(getattr(page, "_groups", [])):
            page.remove(g)
        spin = Adw.PreferencesGroup()
        row = Adw.ActionRow(title=_("Checking your computer…"))
        row.add_prefix(spinner())
        bar = Gtk.ProgressBar(valign=Gtk.Align.CENTER, width_request=160)
        row.add_suffix(bar)
        spin.add(row)
        page.add(spin)
        page._groups = [spin]

        def step(i, n):
            bar.set_fraction((i + 1) / n)
            return False
        threading.Thread(target=lambda: GLib.idle_add(
            self.show, r, page, r.run(lambda i, n: GLib.idle_add(step, i, n))), daemon=True).start()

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
        rg = self.report_group(r, [(r, results)])
        page.add(rg)
        page._groups = [grp, rg]
        page._key = self.key(results)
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
        if fix.action == "bios":
            dlg = BiosWizard(self)
            dlg.connect("closed", lambda *_a: self.refresh(r, page))
            dlg.present(self)
            return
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
            undo = core.prepare_undo(fix) if not getattr(fix, "is_undo", False) else None
            ok, out = core.run_fix_stream(fix, lambda f, l: GLib.idle_add(dlg.update, f, l))
            GLib.idle_add(dlg.finish, ok, out)
            GLib.idle_add(self.done_toast, ok, undo, fix, r, page)
        threading.Thread(target=work, daemon=True).start()

    def done_toast(self, ok, undo, fix, r, page):
        """'Fixed' – with an Undo button for 15 seconds when the change can be reversed."""
        t = Adw.Toast(title=_("Fixed") if ok else _("That didn't work"))
        if ok and undo:
            t.set_button_label(_("Undo"))
            t.set_timeout(15)
            u = core.Fix(_("Undo"), undo, root=fix.root)
            u.is_undo = True
            t.connect("button-clicked", lambda *_a: self.start_fix(u, r, page))
        self.toast.add_toast(t)
        return False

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
        themes = [("system", _("Follow the device")), ("dark", _("On")), ("light", _("Off"))]
        theme = Adw.ComboRow(title=_("Dark mode"), model=Gtk.StringList.new([t for _k, t in themes]))
        theme.set_selected([k for k, _t in themes].index(s["theme"]))

        def on_theme(row, _p):
            s["theme"] = themes[row.get_selected()][0]
            settings.save(s)
            apply_theme(s["theme"])
        theme.connect("notify::selected", on_theme)
        look.add(theme)

        langs = [("system", _("Follow the device")), ("en", "English"), ("de", "Deutsch"), ("es", "Español"),
                 ("fr", "Français"), ("pl", "Polski"), ("pt", "Português"), ("ru", "Русский"),
                 ("sv", "Svenska")]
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

        about = Adw.PreferencesGroup(title=_("Help make Distrofix better"))
        ver_row = Adw.ActionRow(title=_("Version {}").format(VERSION), subtitle=_("Up to date"))
        ver_row.add_prefix(Gtk.Image(icon_name="software-update-available-symbolic"))
        ver_btn = Gtk.Button(label=_("Check for updates"), valign=Gtk.Align.CENTER,
                             tooltip_text=_("Asks GitHub right now if there is a newer Distrofix"))

        def on_check(_b):
            ver_btn.set_sensitive(False)
            ver_row.set_subtitle(_("Checking…"))

            def got(ver):
                ver_btn.set_sensitive(True)
                ver_row.set_subtitle(_("Distrofix {} is available").format(ver) if ver else _("Up to date"))
                if ver and win:
                    win.show_update(ver)  # the bar on the main window gets the Update button
                return False
            threading.Thread(target=lambda: GLib.idle_add(got, updater.newer_version(VERSION, force=True)),
                             daemon=True).start()
        ver_btn.connect("clicked", on_check)
        ver_row.add_suffix(ver_btn)
        about.add(ver_row)
        links = [("mail-send-symbolic", _("Send feedback"), _("Tell us what's missing or what didn't work"), FEEDBACK_URL)]
        if DONATE_URL:
            links.append(("emote-love-symbolic", _("Donate"), _("Distrofix is free – a small gift keeps it going"),
                          DONATE_URL))
        for icon, title, sub, url in links:
            row = Adw.ActionRow(title=title, subtitle=sub, activatable=True, tooltip_text=sub)
            row.add_prefix(Gtk.Image(icon_name=icon))
            if url == FEEDBACK_URL:
                row.connect("activated", lambda _r: feedback_dialog(
                    dlg, _("Send feedback"), sent=lambda m: dlg.add_toast(Adw.Toast(title=m, timeout=4))))
            else:
                row.add_suffix(Gtk.Image(icon_name="insert-link-symbolic"))
                row.connect("activated", lambda _r, u=url: Gtk.UriLauncher(uri=u).launch(win, None, None, None))
            about.add(row)
        page.add(about)
        dlg.present(win)

    def on_about(self, *_a):
        Adw.AboutDialog(application_name=APP_NAME, application_icon=APP_ID, version=VERSION,
                        developer_name="Dazfasta", license_type=Gtk.License.GPL_3_0,
                        website="https://github.com/Dazfasta",
                        comments=_("Fixes common Linux problems with one click.")).present(self.props.active_window)


if __name__ == "__main__":
    sys.exit(App().run(sys.argv))
