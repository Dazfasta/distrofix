"""Coming from Windows: the Windows drive, Windows programs and anti-cheat games."""
import json, os, re, time, urllib.request
from core import Recipe, Result, Fix, OK, WARN, FAIL, INFO, recipe, sh, have, read, human
from i18n import _

# ---------- the Windows drive (NTFS) ----------


def ntfs_drives():
    code, out = sh(["lsblk", "-J", "-b", "-o", "PATH,FSTYPE,LABEL,SIZE,MOUNTPOINT"])
    if code:
        return None
    parts = []
    def walk(n):
        for d in n:
            # skip small Windows system partitions (Recovery, EFI, MSR)
            if d.get("fstype") == "ntfs" and int(d.get("size") or 0) > 5 * 1024 ** 3:
                parts.append(d)
            walk(d.get("children", []))
    walk(json.loads(out).get("blockdevices", []))
    if not parts:
        return None
    _c, log = sh(["journalctl", "-k", "-b", "--no-pager", "-o", "cat", "-g", "ntfs"], timeout=20)
    res = []
    for p in parts:
        name = p.get("label") or p["path"]
        dev = os.path.basename(p["path"])
        dirty = re.search(rf"{dev}.*(dirty|hibernat|unclean)", log, re.I)
        if dirty:
            res.append(Result(FAIL, _("{} is locked by Windows").format(name),
                              _("Windows 'Fast Startup' leaves the drive half-closed, so Linux only opens "
                                "it read-only. Best fix: in Windows, turn off Fast Startup (Control Panel → "
                                "Power Options) and shut down normally. Quick fix: clear the flag here."),
                              Fix(_("Unlock"), ["ntfsfix", "-d", p["path"]], root=True,
                                  explain=_("Clears Windows' 'not closed properly' flag. Only do this if "
                                            "Windows is shut down, not hibernated."))))
        elif not p.get("mountpoint"):
            res.append(Result(INFO, _("Windows drive {} ({}) isn't open").format(name, human(int(p["size"]))), "",
                              Fix(_("Open"), ["udisksctl", "mount", "-b", p["path"]], confirm=False)))
        else:
            res.append(Result(OK, _("Windows drive {} is open at {}").format(name, p["mountpoint"])))
    return res


# ---------- Windows programs → Linux ----------

# (windows name, linux alternative, flatpak id)
ALTERNATIVES = [
    ("Photoshop", "Krita / GIMP", "org.kde.krita"),
    ("Microsoft Office", "ONLYOFFICE / LibreOffice", "org.onlyoffice.desktopeditors"),
    ("Illustrator", "Inkscape", "org.inkscape.Inkscape"),
    ("Premiere Pro", "Kdenlive", "org.kde.kdenlive"),
    ("Discord", "Vesktop (Discord)", "dev.vencord.Vesktop"),
    ("Notepad++", "Kate", "org.kde.kate"),
    ("Lightroom", "darktable", "org.darktable.Darktable"),
    ("Battle.net / Epic / GOG", "Heroic / Lutris", "com.heroicgameslauncher.hgl"),
]


def windows_programs():
    have_fp = have("flatpak")
    _c, installed = sh(["flatpak", "list", "--app", "--columns=application"]) if have_fp else (0, "")
    res = []
    for win, linux, fid in ALTERNATIVES:
        if fid in installed:
            continue
        fix = Fix(_("Install {}").format(linux.split(" /")[0]), ["flatpak", "install", "-y", "--user", "flathub", fid],
                  explain=_("Installs from Flathub, the Linux app store.")) if have_fp else None
        res.append(Result(INFO, _("Instead of {}: {}").format(win, linux), "", fix))
    if have_fp and "com.usebottles.bottles" not in installed:
        res.append(Result(INFO, _("Need a program that only exists for Windows?"),
                          _("Bottles runs many Windows programs – just pick the .exe."),
                          Fix(_("Install Bottles"), ["flatpak", "install", "-y", "--user", "flathub",
                                                     "com.usebottles.bottles"],
                              explain=_("Installs from Flathub, the Linux app store."))))
    return res


# ---------- anti-cheat ----------

CACHE = os.path.expanduser("~/.cache/fixapp/anticheat.json")
URL = "https://raw.githubusercontent.com/AreWeAntiCheatYet/AreWeAntiCheatYet/master/games.json"


def _anticheat_db():
    try:
        if time.time() - os.path.getmtime(CACHE) < 7 * 86400:
            return json.load(open(CACHE))
    except (OSError, ValueError):
        pass
    try:
        with urllib.request.urlopen(URL, timeout=10) as r:
            data = json.loads(r.read())
        os.makedirs(os.path.dirname(CACHE), exist_ok=True)
        json.dump(data, open(CACHE, "w"))
        return data
    except (OSError, ValueError):
        return None


def anticheat():
    from recipes.games import STEAM, _steam_libraries
    if not STEAM:
        return None
    names = set()
    for lib in [STEAM] + _steam_libraries():
        for acf in os.listdir(os.path.join(lib, "steamapps")) if os.path.isdir(os.path.join(lib, "steamapps")) else []:
            if acf.startswith("appmanifest_"):
                m = re.search(r'"name"\s+"([^"]+)"', read(os.path.join(lib, "steamapps", acf)))
                if m:
                    names.add(m.group(1).lower())
    if not names:
        return None
    db = _anticheat_db()
    if db is None:
        return Result(INFO, _("Couldn't check anti-cheat games (no internet)"))
    blocked = [g["name"] for g in db if g.get("name", "").lower() in names
               and g.get("status") in ("Denied", "Broken")]
    if not blocked:
        return Result(OK, _("None of your Steam games is blocked by anti-cheat"))
    return Result(WARN, _("Won't work on Linux (anti-cheat): {}").format(", ".join(blocked)),
                  _("The game's anti-cheat blocks Linux. This can't be fixed on your side – only the "
                    "game's makers can allow it."))


recipe(Recipe("windows", "computer-symbolic", _("Coming from Windows"),
              _("Windows drive, programs, anti-cheat"),
              ["windows", "ntfs", "drive", "disk", "photoshop", "office", "program", "exe",
               "anticheat", "anti-cheat", "valorant", "fortnite", "disk", "program"],
              [ntfs_drives, anticheat, windows_programs]))
