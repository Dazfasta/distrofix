"""Coming from Windows: the Windows drive and Windows programs."""
import json, os, re
from core import Recipe, Result, Fix, OK, FAIL, INFO, recipe, sh, have, human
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

# (windows name, linux alternative, flatpak id, programs that count as already installed)
ALTERNATIVES = [
    ("Photoshop", "Krita / GIMP", "org.kde.krita", ("krita", "gimp")),
    ("Microsoft Office", "LibreOffice", "org.libreoffice.LibreOffice", ("libreoffice", "soffice"),
     _("Free and open, and comes with most distros.")),
    ("Microsoft Office", "ONLYOFFICE", "org.onlyoffice.desktopeditors", ("onlyoffice-desktopeditors", "onlyoffice"),
     _("Looks like Microsoft Office and opens Word and PowerPoint files best.")),
    ("Illustrator", "Inkscape", "org.inkscape.Inkscape", ("inkscape",)),
    ("Premiere Pro", "Kdenlive", "org.kde.kdenlive", ("kdenlive",)),
    ("Discord", "Vesktop (Discord)", "dev.vencord.Vesktop", ("vesktop", "discord")),
    ("Notepad++", "Kate", "org.kde.kate", ("kate",)),
    ("Lightroom", "darktable", "org.darktable.Darktable", ("darktable",)),
    ("Battle.net / Epic / GOG", "Heroic / Lutris", "com.heroicgameslauncher.hgl", ("heroic", "lutris")),
]


def windows_programs():
    have_fp = have("flatpak")
    _c, installed = sh(["flatpak", "list", "--app", "--columns=application"]) if have_fp else (0, "")
    res = []
    for win, linux, fid, bins, *detail in ALTERNATIVES:
        if fid in installed or any(have(b) for b in bins):
            continue  # already has it (Flatpak or from the distro)
        fix = Fix(_("Install {}").format(linux.split(" /")[0]), ["flatpak", "install", "-y", "--user", "flathub", fid],
                  explain=_("Installs from Flathub, the Linux app store.")) if have_fp else None
        res.append(Result(INFO, _("Instead of {}: {}").format(win, linux), detail[0] if detail else "", fix))
    if have_fp and "com.usebottles.bottles" not in installed:
        res.append(Result(INFO, _("Need a program that only exists for Windows?"),
                          _("Bottles runs many Windows programs – just pick the .exe."),
                          Fix(_("Install Bottles"), ["flatpak", "install", "-y", "--user", "flathub",
                                                     "com.usebottles.bottles"],
                              explain=_("Installs from Flathub, the Linux app store."))))
    return res


# ---------- anti-cheat ----------

recipe(Recipe("windows", "computer-symbolic", _("Coming from Windows"),
              _("Windows drive and programs"),
              ["windows", "ntfs", "drive", "disk", "photoshop", "office", "program", "exe"],
              [ntfs_drives, windows_programs]))
