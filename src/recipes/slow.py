"""The computer is slow: full disk, hot CPU, low memory, big logs and caches."""
import glob, os
from core import (Recipe, Result, Fix, OK, WARN, FAIL, recipe, sh, read, have,
                  distro, human)
from i18n import _


def disks():
    res, seen = [], set()
    for mount in ("/", os.path.expanduser("~")):
        st = os.statvfs(mount)
        if st.f_fsid in seen:
            continue
        seen.add(st.f_fsid)
        total, free = st.f_blocks * st.f_frsize, st.f_bavail * st.f_frsize
        used = 100 - free * 100 / total
        name = _("System disk") if mount == "/" else _("Home folder")
        txt = _("{}: {} free of {} ({:.0f}% used)").format(name, human(free), human(total), used)
        fix = Fix(_("Show what's using space"), ["baobab", mount], confirm=False) if have("baobab") else None
        if used >= 95:
            res.append(Result(FAIL, txt, _("A nearly full disk makes everything slow and "
                                           "can stop updates and games."), fix))
        elif used >= 85:
            res.append(Result(WARN, txt, "", fix))
        else:
            res.append(Result(OK, txt))
    return res


def pkg_cache():
    fam = distro()
    paths = {"arch": "/var/cache/pacman/pkg", "debian": "/var/cache/apt/archives",
             "fedora": "/var/cache/dnf"}
    path = paths.get(fam)
    if not path or not os.path.isdir(path):
        return None
    _c, out = sh(["du", "-sb", path], timeout=30)
    size = int(out.split()[0]) if out and out.split()[0].isdigit() else 0
    if size < 1 << 30:
        return Result(OK, _("Package cache is small ({})").format(human(size)))
    cmds = {"arch": (["paccache", "-rk1"] if have("paccache") else ["pacman", "-Sc", "--noconfirm"]),
            "debian": ["apt-get", "clean"], "fedora": ["dnf", "clean", "packages"]}
    return Result(WARN, _("Old update files use {}").format(human(size)),
                  _("Copies of every downloaded update are kept. They're safe to remove."),
                  Fix(_("Clean up"), cmds[fam], root=True,
                      explain=_("Removes old downloaded update files. Installed programs are not touched.")))


def journal():
    if not have("journalctl"):
        return None
    _c, out = sh(["journalctl", "--disk-usage"])
    # "Archived and active journals take up 1.2G in the file system."
    import re
    m = re.search(r"([\d.]+)([KMGT])", out)
    if not m:
        return None
    size = float(m.group(1)) * {"K": 1 << 10, "M": 1 << 20, "G": 1 << 30, "T": 1 << 40}[m.group(2)]
    if size < 1 << 30:
        return Result(OK, _("System logs are small ({})").format(human(size)))
    return Result(WARN, _("System logs use {}").format(human(size)), "",
                  Fix(_("Shrink to 200 MB"), ["journalctl", "--vacuum-size=200M"], root=True,
                      explain=_("Deletes the oldest system log entries.")))


def temperature():
    temps = []
    for d in glob.glob("/sys/class/hwmon/hwmon*"):
        if read(f"{d}/name") in ("coretemp", "k10temp", "zenpower"):
            for f in glob.glob(f"{d}/temp*_input"):
                v = read(f)
                if v.isdigit():
                    temps.append(int(v) / 1000)
    if not temps:
        return None
    t = max(temps)
    if t >= 95:
        return Result(FAIL, _("The processor is very hot ({:.0f} °C)").format(t),
                      _("It slows itself down to cool off. Clean dust from the fans and check "
                        "that nothing is running in the background."))
    if t >= 85:
        return Result(WARN, _("The processor is warm ({:.0f} °C)").format(t))
    return Result(OK, _("Processor temperature is fine ({:.0f} °C)").format(t))


def memory():
    info = {}
    for line in read("/proc/meminfo").splitlines():
        k, _s, v = line.partition(":")
        info[k] = int(v.split()[0]) * 1024 if v.split() else 0
    total, avail = info.get("MemTotal", 0), info.get("MemAvailable", 0)
    if not total:
        return None
    used = 100 - avail * 100 / total
    txt = _("Memory: {} free of {}").format(human(avail), human(total))
    if used >= 90:
        return Result(FAIL, txt, _("Almost all memory is used, so the computer swaps to disk. "
                                   "Close programs you don't need (browser tabs use a lot)."))
    return Result(OK, txt)


def busy():
    # %CPU over the last 2 seconds (ps shows a lifetime average, which lies for new processes)
    import time as _t
    def snap():
        d = {}
        for pid in os.listdir("/proc"):
            if pid.isdigit():
                f = read(f"/proc/{pid}/stat").rsplit(")", 1)
                if len(f) == 2:
                    parts = f[1].split()
                    d[pid] = (int(parts[11]) + int(parts[12]), read(f"/proc/{pid}/comm"))
        return d
    a = snap(); _t.sleep(2); b = snap()
    hz = os.sysconf("SC_CLK_TCK")
    me = {str(os.getpid()), str(os.getppid())}
    use = sorted(((b[p][0] - a[p][0]) / hz / 2 * 100, b[p][1], p) for p in b if p in a and p not in me)
    hogs = [x for x in reversed(use[-3:]) if x[0] >= 50]
    if not hogs:
        return Result(OK, _("No program is hogging the processor"))
    cpu, name, pid = hogs[0]
    mine = os.stat(f"/proc/{pid}").st_uid == os.getuid() if os.path.exists(f"/proc/{pid}") else False
    return Result(WARN, _("{} is using a lot of processor power ({:.0f}%)").format(name, cpu),
                  _("If you don't need it right now, close it."),
                  Fix(_("Close {}").format(name), ["kill", pid],
                      explain=_("Closes {}. Anything unsaved in it is lost.").format(name)) if mine else None)


def coredumps():
    path = "/var/lib/systemd/coredump"
    if not os.path.isdir(path):
        return None
    try:
        size = sum(os.path.getsize(os.path.join(path, f)) for f in os.listdir(path))
    except OSError:
        return None
    if size < 1 << 30:
        return None
    return Result(WARN, _("Crash reports use {}").format(human(size)),
                  _("When programs crash, a copy of their memory is saved here."),
                  Fix(_("Delete crash reports"), ["find", path, "-type", "f", "-delete"], root=True,
                      explain=_("Deletes saved crash reports. Nothing else is touched.")))


recipe(Recipe("slow", "power-profile-performance-symbolic", _("Computer is slow"),
              _("Full disk, hot processor, low memory"),
              ["slow", "lag", "disk", "space", "full", "hot", "temperature", "memory", "ram",
               "seg", "långsam", "disk", "varm", "minne"],
              [disks, pkg_cache, journal, coredumps, temperature, memory, busy]))
