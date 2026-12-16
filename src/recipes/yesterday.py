"""It worked yesterday: show what changed recently (updates) and undo one of them.

Reads the package manager's own log, highlights the updates that usually break
things (kernel, graphics, sound, desktop …) and offers to go back to the previous
version from the local package cache."""
import glob, os, re, time
from datetime import datetime, timedelta
from core import Recipe, Result, Fix, OK, WARN, FAIL, INFO, recipe, sh, read, distro, have
from i18n import _

DAYS = 4
IMPORTANT = re.compile(r"^(linux(-lts|-zen|-hardened)?(-headers)?|linux-firmware.*|.*nvidia.*|"
                       r"(lib32-)?mesa.*|(lib32-)?vulkan.*|.*pipewire.*|wireplumber|systemd|glibc|"
                       r"gnome-shell|mutter|gdm|plasma-.*|kwin|sddm|xorg-server.*|.*wayland.*|"
                       r"steam|wine.*|proton.*|bluez.*|networkmanager|grub|"
                       r"linux-image-.*|firmware-.*|xserver-xorg-core)$")
NEEDS_REBOOT = re.compile(r"^(linux(-lts|-zen|-hardened)?|linux-image-.*|.*nvidia.*|systemd|glibc|"
                          r"linux-firmware.*|mesa)$")


def family(name):
    if re.match(r"^linux(-lts|-zen|-hardened)?(-headers)?$", name):
        return "kernel"
    for root in ("nvidia", "mesa", "pipewire", "wine", "vulkan", "bluez", "systemd"):
        if root in name:
            return root
    return name


# ---------- read the update history ----------

def _arch_history(since):
    ev = []
    pat = re.compile(r"^\[(\S+)\] \[ALPM\] (upgraded|downgraded|installed|removed) (\S+) \((.+)\)")
    for line in read("/var/log/pacman.log").splitlines():
        m = pat.match(line)
        if not m:
            continue
        try:
            when = datetime.fromisoformat(m.group(1))
        except ValueError:
            continue
        if when.timestamp() < since:
            continue
        old, new = (m.group(4).split(" -> ") + [""])[:2] if "->" in m.group(4) else ("", m.group(4))
        ev.append({"when": when, "action": m.group(2), "name": m.group(3), "old": old, "new": new})
    return ev


def _debian_history(since):
    ev, when = [], None
    for line in read("/var/log/apt/history.log").splitlines():
        if line.startswith("Start-Date:"):
            try:
                when = datetime.strptime(line.split(":", 1)[1].strip(), "%Y-%m-%d  %H:%M:%S")
            except ValueError:
                when = None
        elif when and when.timestamp() >= since and line.startswith(("Upgrade:", "Install:", "Downgrade:", "Remove:")):
            action = {"Upgrade": "upgraded", "Install": "installed", "Downgrade": "downgraded",
                      "Remove": "removed"}[line.split(":")[0]]
            for name, vers in re.findall(r"([\w.+-]+):\w+ \(([^)]*)\)", line):
                parts = [v.strip() for v in vers.split(",")]
                old, new = (parts + [""])[:2] if action == "upgraded" else ("", parts[0])
                ev.append({"when": when, "action": action, "name": name, "old": old, "new": new})
    return ev


def _rpm_history(since):
    """rpm keeps the install time of every package – readable without admin rights."""
    code, out = sh(["rpm", "-qa", "--qf", "%{INSTALLTIME} %{NAME} %{VERSION}-%{RELEASE}\\n"], timeout=60)
    if code:
        return []
    ev = []
    for line in out.splitlines():
        try:
            t, name, ver = line.split(" ", 2)
            t = int(t)
        except ValueError:
            continue
        if t >= since and not name.startswith("gpg-pubkey"):
            ev.append({"when": datetime.fromtimestamp(t), "action": "upgraded", "name": name, "old": "", "new": ver})
    return ev


def history(days=DAYS):
    since = time.time() - days * 86400
    fam = distro()
    if fam == "arch":
        return _arch_history(since)
    if fam == "debian":
        return _debian_history(since)
    if fam in ("fedora", "suse") or have("rpm") and not have("pacman") and not have("dpkg"):
        return _rpm_history(since)
    return None


# ---------- undo ----------

def _cached(name, ver):
    for f in glob.glob(f"/var/cache/pacman/pkg/{glob.escape(name)}-{glob.escape(ver)}-*.pkg.tar.*"):
        if not f.endswith(".sig"):
            return f
    return None


def undo_fix(e, events):
    """Fix that goes back to the previous version of e (and its partner packages)."""
    fam = distro()
    if e["action"] != "upgraded":
        return None
    if fam == "fedora" and not e["old"]:
        # rpm doesn't remember the old version – dnf picks the previous one from the repos
        return Fix(_("Go back"), ["dnf", "downgrade", "-y", e["name"]], root=True,
                   explain=_("Installs the previous version of {}.").format(e["name"]) + "\n\n" +
                   _("The next system update will install the new version again, so wait with "
                     "updating until the problem is fixed."))
    if not e["old"]:
        return None
    minute = e["when"].replace(second=0, microsecond=0)
    group = [x for x in events if x["action"] == "upgraded" and family(x["name"]) == family(e["name"])
             and x["when"].replace(second=0, microsecond=0) == minute]
    explain = _("Installs the version you had before: {}.").format(
        ", ".join(f"{x['name']} {x['old']}" for x in group)) + "\n\n" + \
        _("The next system update will install the new version again, so wait with "
          "updating until the problem is fixed.")
    if fam == "arch":
        files = [_cached(x["name"], x["old"]) for x in group]
        if not all(files):
            return None
        return Fix(_("Go back"), ["pacman", "-U", "--noconfirm"] + files, root=True, explain=explain)
    if fam == "debian":
        return Fix(_("Go back"), ["apt-get", "install", "-y", "--allow-downgrades"] +
                   [f"{x['name']}={x['old']}" for x in group], root=True, explain=explain)
    if fam == "fedora":
        return Fix(_("Go back"), ["dnf", "downgrade", "-y"] + [f"{x['name']}-{x['old']}" for x in group],
                   root=True, explain=explain)
    return None


# ---------- checks ----------

def boot_time():
    up = float(read("/proc/uptime", "0").split()[0])
    return time.time() - up


def kernel_modules():
    """After a kernel update without restart, new USB devices/drivers can't load."""
    from core import in_container
    if in_container():
        return None
    rel = os.uname().release
    if os.path.isdir(f"/usr/lib/modules/{rel}") or os.path.isdir(f"/lib/modules/{rel}"):
        return None
    return Result(FAIL, _("The system was updated but not restarted"),
                  _("The running kernel's drivers were replaced. New USB devices, sound or Wi-Fi "
                    "may stop working until you restart."),
                  Fix(_("Restart now"), ["systemctl", "reboot"],
                      explain=_("Restarts the computer. Save your work first.")))


def pending_reboot():
    from core import in_container
    if in_container():
        return None
    ev = history(days=30) or []
    boot = boot_time()
    late = sorted({e["name"] for e in ev if e["when"].timestamp() > boot and NEEDS_REBOOT.match(e["name"])})
    if not late:
        return None
    return Result(WARN, _("Restart to finish updating"),
                  _("Updated since you last started the computer: {}").format(", ".join(late[:6])),
                  Fix(_("Restart now"), ["systemctl", "reboot"],
                      explain=_("Restarts the computer. Save your work first.")))


def recent_changes():
    ev = history()
    if ev is None:
        return Result(INFO, _("Update history isn't supported on this distro yet"))
    if not ev:
        return Result(OK, _("Nothing was updated in the last {} days").format(DAYS),
                      _("So an update probably isn't the cause."))
    res = []
    imp = [e for e in ev if IMPORTANT.match(e["name"]) and not e["name"].endswith("-headers")
           and (e["action"] != "installed" or NEEDS_REBOOT.match(e["name"]))]
    shown = set()
    for e in sorted(imp, key=lambda x: x["when"], reverse=True):
        key = (family(e["name"]), e["when"].replace(second=0, microsecond=0))
        if key in shown:
            continue
        shown.add(key)
        when = e["when"].strftime("%a %d %b %H:%M")
        if e["action"] == "upgraded" and not e["old"]:
            title = _("{} updated to {}").format(e["name"], e["new"])
        elif e["action"] == "upgraded":
            title = _("{} updated: {} → {}").format(e["name"], e["old"], e["new"])
        elif e["action"] == "installed":
            title = _("{} installed ({})").format(e["name"], e["new"])
        elif e["action"] == "removed":
            title = _("{} removed").format(e["name"])
        else:
            title = _("{} changed to {}").format(e["name"], e["new"])
        res.append(Result(INFO, title, when, undo_fix(e, ev)))
    others = len(ev) - len(imp)
    last = max(e["when"] for e in ev).strftime("%a %d %b %H:%M")
    res.insert(0, Result(WARN if imp else INFO,
                         _("{} change(s) in the last {} days – latest {}").format(len(ev), DAYS, last),
                         _("Important ones are listed below. If something broke right after an "
                           "update, press Go back on the likely one.") if imp else
                         _("Only smaller programs were updated.")))
    if others and imp:
        res.append(Result(INFO, _("…and {} smaller update(s)").format(others)))
    return res


recipe(Recipe("yesterday", "document-open-recent-symbolic", _("It worked yesterday"),
              _("See what changed and undo it"),
              ["yesterday", "broke", "broken", "update", "undo", "rollback", "downgrade", "changed",
               "igår", "uppdatering", "slutade", "backa", "trasig"],
              [kernel_modules, pending_reboot, recent_changes]))
