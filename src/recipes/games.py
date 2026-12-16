"""Game doctor: why won't my game start / why does it crash?

Looks at Steam's own log for games that closed right after starting, at crash
reports from Wine/Proton games, and at the system settings games need."""
import json, os, re, time, urllib.request
from datetime import datetime
from core import Recipe, Result, Fix, OK, WARN, FAIL, INFO, recipe, sh, read, have, distro, install_cmd, to_bios_fix
from i18n import _

STEAM = next((p for p in (os.path.expanduser("~/.local/share/Steam"), os.path.expanduser("~/.steam/steam"),
                          os.path.expanduser("~/.var/app/com.valvesoftware.Steam/data/Steam"))
              if os.path.isdir(p)), None)
SYSCTL_FILE = "/etc/sysctl.d/80-distrofix-games.conf"


def sysctl_fix(label, key, value, explain):
    script = (f"grep -v '^{key}' {SYSCTL_FILE} 2>/dev/null > {SYSCTL_FILE}.new; "
              f"echo '{key} = {value}' >> {SYSCTL_FILE}.new; mv {SYSCTL_FILE}.new {SYSCTL_FILE}; "
              f"sysctl -w {key}={value}")
    return Fix(label, ["sh", "-c", script], root=True,
               explain=explain + "\n\n" + _("Saved in {} so it stays after a restart. Delete that "
                                            "file to undo.").format(SYSCTL_FILE))


# ---------- Steam: games that closed right after starting ----------

def _steam_games():
    """{appid: name} for every installed Steam game."""
    out = {}
    for lib in ([STEAM] + _steam_libraries()) if STEAM else []:
        d = os.path.join(lib, "steamapps")
        for f in os.listdir(d) if os.path.isdir(d) else []:
            m = re.search(r'"name"\s+"([^"]+)"', read(os.path.join(d, f))) if f.startswith("appmanifest_") else None
            if m:
                out[f[12:-4]] = m.group(1)
    return out


def _steam_name(appid, cmd):
    name = _steam_games().get(str(appid))
    if name:
        return name
    exe = re.findall(r'([^/"\']+\.exe)', cmd)
    return exe[-1] if exe else f"AppID {appid}"


def _steam_libraries():
    vdf = read(os.path.join(STEAM or "", "steamapps", "libraryfolders.vdf"))
    return re.findall(r'"path"\s+"([^"]+)"', vdf)


def steam_quick_exits():
    if not STEAM:
        return None
    log = read(os.path.join(STEAM, "logs", "gameprocess_log.txt"))
    pat = re.compile(r'^\[([\d-]+ [\d:]+)\] Game process (added|removed)\s*: AppID (\d+) "(.*)", ProcID')
    started, quick = {}, {}
    week = time.time() - 7 * 86400
    for line in log.splitlines():
        m = pat.match(line)
        if not m:
            continue
        when = datetime.strptime(m.group(1), "%Y-%m-%d %H:%M:%S").timestamp()
        key = (m.group(3), m.group(4)[-120:])
        if m.group(2) == "added":
            started.setdefault(key, when)
        elif key in started:
            dur = when - started.pop(key)
            if dur < 30 and when > week:
                name = _steam_name(m.group(3), m.group(4))
                quick.setdefault(name, [0, m.group(3), dur])
                quick[name][0] += 1
    if not quick:
        return Result(OK, _("No Steam game closed right after starting this week"))
    res = []
    for name, (n, appid, dur) in quick.items():
        detail = _("Closed after {:.0f} seconds – it probably crashed while starting. "
                   "Try another Proton version: right-click the game → Properties → Compatibility.").format(dur)
        res.append(Result(FAIL, _("{} crashed at start ({}×)").format(name, n), detail))
    return res


# ---------- crash reports from Windows games ----------

def wine_crashes():
    if not have("coredumpctl"):
        return None
    _c, out = sh(["coredumpctl", "list", "--since", "-7d", "--no-pager", "--no-legend"], timeout=20)
    counts = {}
    for line in out.splitlines():
        exe = line.split()[-2] if len(line.split()) > 2 else ""
        base = os.path.basename(exe)
        if base.lower().endswith(".exe") or "wine" in base or "proton" in exe.lower():
            counts[base] = counts.get(base, 0) + 1
    if not counts:
        return None
    return [Result(WARN, _("{} crashed {} time(s) this week").format(n, c),
                   _("A Windows game (through Wine/Proton) crashed. Updating the game or "
                     "trying another Proton/Wine version often helps.")) for n, c in counts.items()]


# ---------- system settings games need ----------

def vulkan():
    if not have("vulkaninfo"):
        cmd = install_cmd(["vulkan-tools"])
        return Result(INFO, _("Can't test graphics yet"), _("A small tool is needed to test Vulkan."),
                      Fix(_("Install"), cmd, root=True) if cmd else None)
    code, out = sh(["vulkaninfo", "--summary"], timeout=20)
    gpus = re.findall(r"deviceName\s*=\s*(.+)", out)
    real = [g for g in gpus if "llvmpipe" not in g.lower()]
    if code or not gpus:
        return Result(FAIL, _("Vulkan doesn't work"),
                      _("Almost all Windows games on Linux need Vulkan. Check the graphics driver "
                        "under Drivers & firmware."))
    if not real:
        return Result(FAIL, _("Games would run on the processor, not the graphics card"),
                      _("Vulkan only found software rendering (llvmpipe). Install the graphics driver."))
    return Result(OK, _("Vulkan works: {}").format(real[0].strip()))


def vulkan32():
    """Steam and Proton need 32-bit graphics libraries too."""
    if distro() != "arch":
        return None
    nvidia = os.path.isdir("/sys/module/nvidia")
    need = "lib32-nvidia-utils" if nvidia else "lib32-vulkan-radeon"
    probe = "/usr/lib32/libGLX_nvidia.so.0" if nvidia else "/usr/share/vulkan/icd.d/radeon_icd.i686.json"
    if not nvidia and not os.path.exists("/usr/share/vulkan/icd.d/radeon_icd.x86_64.json"):
        return None   # Intel or unknown – skip rather than guess
    if os.path.exists(probe):
        return Result(OK, _("32-bit graphics driver is installed"))
    return Result(FAIL, _("32-bit graphics driver is missing"),
                  _("Steam and many games need it, or they won't start."),
                  Fix(_("Install"), install_cmd([need]), root=True,
                      explain=_("Installs {} from the official repositories.").format(need)))


def max_map_count():
    v = read("/proc/sys/vm/max_map_count")
    if not v.isdigit() or int(v) >= 1048576:
        return Result(OK, _("Memory map limit is high enough for big games"))
    return Result(WARN, _("Memory map limit is low ({})").format(v),
                  _("Some big games (for example CS2, Hogwarts Legacy, Star Citizen) crash with a low limit."),
                  sysctl_fix(_("Raise limit"), "vm.max_map_count", 1048576,
                             _("Raises vm.max_map_count to 1048576, the same as SteamOS uses.")))


def split_lock():
    if read("/proc/sys/kernel/split_lock_mitigate") != "1":
        return None
    _c, out = sh(["journalctl", "-k", "-b", "--no-pager", "-o", "cat", "-g", "split_lock"], timeout=20)
    if "split_lock" not in out:
        return Result(OK, _("No split-lock slowdowns"))
    games = sorted(set(re.findall(r"comm:\s*(\S+)", out)))[:4]
    return Result(FAIL, _("Games are being slowed down on purpose (split lock)"),
                  _("Linux pauses programs that do 'split locks'. Some games do it all the time and "
                    "run at half speed. Seen from: {}").format(", ".join(games) or "?"),
                  sysctl_fix(_("Stop the slowdown"), "kernel.split_lock_mitigate", 0,
                             _("Turns off the split-lock pause, like SteamOS does.")))


def file_limit():
    _c, out = sh(["sh", "-c", "ulimit -Hn"])
    if out.isdigit() and int(out) < 524288:
        return Result(WARN, _("Open-file limit is low ({})").format(out),
                      _("Wine/Proton's 'esync' needs a high limit. Most distros fixed this – "
                        "update your system."))
    return None


def gamemode():
    if have("gamemoded"):
        return Result(OK, _("GameMode is installed"))
    cmd = install_cmd(["gamemode", "lib32-gamemode"] if distro() == "arch" else ["gamemode"])
    return Result(INFO, _("GameMode isn't installed"),
                  _("GameMode gives games full CPU power while they run."),
                  Fix(_("Install"), cmd, root=True,
                      explain=_("Installs GameMode from the official repositories.")) if cmd else None)


recipe(Recipe("games", "applications-games-symbolic", _("Game won't start"),
              _("Crashes, black screen, slow games"),
              ["game", "games", "steam", "proton", "wine", "lutris", "crash", "start", "launch",
               "spel", "startar", "kraschar", "svart"],
              [steam_quick_exits, wine_crashes, vulkan, vulkan32, max_map_count, split_lock,
               file_limit, gamemode]))


# ---------- Linux anti-cheat (Easy Anti-Cheat v2, e.g. Fortnite) readiness ----------

def _efi_var(prefix):
    import glob as g
    f = next(iter(g.glob(f"/sys/firmware/efi/efivars/{prefix}-*")), None)
    try:
        return open(f, "rb").read()[4:] if f else None
    except OSError:
        return None


def anticheat_ready():
    if not os.path.isdir("/sys/firmware/efi"):
        return Result(FAIL, _("The computer starts in old BIOS mode"),
                      _("Linux anti-cheat needs UEFI mode. This means reinstalling – not something to "
                        "change lightly."))
    res = []
    sb, setup = _efi_var("SecureBoot"), _efi_var("SetupMode")
    if sb and sb[0] == 1:
        res.append(Result(OK, _("Secure Boot is on")))
    else:
        res.append(Result(FAIL, _("Secure Boot is off"),
                          _("Turn it on in the BIOS (often under Boot → Secure Boot). Linux must be signed "
                            "first, or the computer won't start – do this step last.")
                          + (" " + _("Your BIOS is in Setup Mode, so new keys can be added.")
                             if setup and setup[0] == 1 else "")))
    res.append(Result(OK, _("TPM 2.0 chip found")) if os.path.exists("/dev/tpmrm0") else
               Result(FAIL, _("No TPM 2.0 chip found"),
                      _("Turn on TPM in the BIOS (Intel: PTT, AMD: fTPM)."), to_bios_fix()))
    if os.listdir("/sys/class/iommu") if os.path.isdir("/sys/class/iommu") else []:
        if "iommu=pt" in read("/proc/cmdline"):
            res.append(Result(FAIL, _("IOMMU is in passthrough mode"),
                              _("Remove 'iommu=pt' from the kernel options.")))
        else:
            res.append(Result(OK, _("IOMMU is on")))
    else:
        res.append(Result(FAIL, _("IOMMU is off"),
                          _("Turn it on in the BIOS (Intel: VT-d, AMD: IOMMU / AMD-Vi)."), to_bios_fix()))
    lock = read("/sys/kernel/security/lockdown")
    res.append(Result(OK, _("Kernel lockdown is on")) if "[none]" not in lock and lock else
               Result(WARN, _("Kernel lockdown is off"),
                      _("It turns on by itself when Linux starts with Secure Boot.")))
    return res


CACHE = os.path.expanduser("~/.cache/distrofix/anticheat.json")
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


def blocked_games():
    names = {n.lower() for n in _steam_games().values()}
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


recipe(Recipe("anticheat", "security-medium-symbolic", _("Anti-cheat games"),
              _("Fortnite and other EAC games"),
              ["anticheat", "anti-cheat", "eac", "easy anti-cheat", "fortnite", "secure boot", "tpm",
               "fusk", "valorant"],
              [blocked_games, anticheat_ready]))
