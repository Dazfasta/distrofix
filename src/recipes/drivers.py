"""Drivers & firmware: missing drivers (NVIDIA, Wi-Fi), missing firmware files and
firmware updates for the hardware itself (BIOS, SSD, mouse, dock … via fwupd/LVFS).

Everything is installed from the distro's own repositories – never random websites."""
import glob, json, os, re, time
from core import (Recipe, Result, Fix, OK, WARN, FAIL, INFO, recipe, sh, have, distro, read)
from i18n import _

# How to install packages on each distro family
INSTALL = {"arch": ["pacman", "-S", "--needed", "--noconfirm"],
           "debian": ["apt-get", "install", "-y"],
           "fedora": ["dnf", "install", "-y"],
           "suse": ["zypper", "--non-interactive", "install"]}


def install_fix(label, pkgs, explain):
    fam = distro()
    if fam not in INSTALL:
        return None
    return Fix(label, INSTALL[fam] + pkgs, root=True,
               explain=explain + "\n\n" + _("Installed from your distro's official repositories."))


def _lspci():
    """List PCI devices: [{'slot','class','vendor','device','name','driver'}]."""
    code, out = sh(["lspci", "-nnk"])
    if code:
        return []
    devs, cur = [], None
    for line in out.splitlines():
        if not line.startswith(("\t", " ")):
            m = re.match(r"(\S+) (.+?) \[(\w{4})\]: (.+) \[(\w{4}):(\w{4})\]", line)
            if m:
                cur = {"slot": m.group(1), "class": m.group(3), "name": m.group(4),
                       "vendor": m.group(5), "device": m.group(6), "driver": None}
                devs.append(cur)
        elif cur and "Kernel driver in use:" in line:
            cur["driver"] = line.split(":", 1)[1].strip()
    return devs


# ---------- graphics ----------

def nvidia():
    gpus = [d for d in _lspci() if d["vendor"] == "10de" and d["class"] in ("0300", "0302")]
    if not gpus:
        return None
    g = gpus[0]
    name = re.sub(r".*\[(GeForce[^\]]*|RTX[^\]]*|Quadro[^\]]*)\].*", r"\1", g["name"])
    if g["driver"] == "nvidia":
        _c, ver = sh(["cat", "/sys/module/nvidia/version"])
        return Result(OK, _("NVIDIA driver is installed ({})").format(ver or "?"), name)
    fam = distro()
    if int(g["device"], 16) < 0x1e00:   # older than Turing (GTX 10xx and before)
        return Result(FAIL, _("{} is using the basic driver ({})").format(name, g["driver"] or _("none")),
                      _("This card is older than GTX 16xx, so it needs NVIDIA's legacy driver. "
                        "Search your distro's wiki for \"NVIDIA legacy driver\"."))
    why = _("Without NVIDIA's driver, games run very slowly and DLSS/ray tracing don't work.")
    if fam == "arch":
        kernel_pkg = "nvidia-open" if os.uname().release.endswith("-arch1-1") else "nvidia-open-dkms"
        fix = install_fix(_("Install NVIDIA driver"), [kernel_pkg, "nvidia-utils", "lib32-nvidia-utils"],
                          _("For GeForce GTX 16xx / RTX 20 and newer. Restart the computer afterwards."))
    elif fam == "debian" and have("ubuntu-drivers"):
        fix = Fix(_("Install NVIDIA driver"), ["ubuntu-drivers", "install"], root=True,
                  explain=_("Ubuntu picks the right driver for your card. Restart afterwards."))
    elif fam == "fedora":
        return Result(FAIL, _("{} is using the basic driver ({})").format(name, g["driver"] or _("none")),
                      why + " " + _("On Fedora, turn on RPM Fusion in Software → Software Repositories, "
                                    "then install 'akmod-nvidia'."))
    else:
        fix = None
    return Result(FAIL, _("{} is using the basic driver ({})").format(name, g["driver"] or _("none")), why, fix)


# ---------- network ----------

def network_cards():
    nets = [d for d in _lspci() if d["class"] in ("0280", "0200")]
    res = []
    for n in nets:
        if n["driver"]:
            continue
        txt = _("No driver for: {}").format(n["name"])
        if n["vendor"] == "14e4" and n["class"] == "0280":   # Broadcom Wi-Fi
            pk = {"arch": ["broadcom-wl"], "debian": ["broadcom-sta-dkms"], "fedora": ["broadcom-wl"]}
            fix = install_fix(_("Install Wi-Fi driver"), pk.get(distro(), ["broadcom-wl"]),
                              _("Broadcom Wi-Fi needs an extra driver. Restart afterwards."))
            res.append(Result(FAIL, txt, _("Broadcom Wi-Fi cards need an extra driver."), fix))
        else:
            res.append(Result(FAIL, txt, _("The card has no driver. Often the firmware is missing – "
                                           "see below.")))
    if nets and not res:
        res.append(Result(OK, _("Network cards have drivers")))
    return res


# ---------- firmware files (things the kernel tried to load but couldn't) ----------

def missing_firmware():
    code, out = sh(["journalctl", "-k", "-b", "--no-pager", "-o", "cat"], timeout=20)
    if code:
        return None
    missing = sorted(set(re.findall(r"[Dd]irect firmware load for (\S+) failed", out) +
                         re.findall(r"firmware: failed to load (\S+)", out)))
    if not missing:
        return Result(OK, _("No missing firmware files"))
    pk = {"arch": ["linux-firmware"], "debian": ["linux-firmware"], "fedora": ["linux-firmware"],
          "suse": ["kernel-firmware-all"]}.get(distro(), ["linux-firmware"])
    return Result(WARN, _("{} firmware file(s) are missing").format(len(missing)),
                  ", ".join(missing[:4]) + (" …" if len(missing) > 4 else "") + "\n" +
                  _("Some hardware (often Wi-Fi, Bluetooth or graphics) can't start without them."),
                  install_fix(_("Install firmware"), pk,
                              _("Installs the firmware package. Restart afterwards.")))


# ---------- firmware updates for the devices themselves (fwupd / LVFS) ----------

def firmware_updates():
    if not have("fwupdmgr"):
        return Result(INFO, _("Firmware updates can't be checked"),
                      _("Install 'fwupd' to get updates for BIOS, SSDs, docks, mice and more."),
                      install_fix(_("Install fwupd"), ["fwupd"], _("Installs the firmware update service.")))
    code, out = sh(["fwupdmgr", "get-updates", "--json", "--no-unreported-check"], timeout=60)
    try:
        devs = json.loads(out).get("Devices", [])
    except ValueError:
        devs = []
    ups = [(d.get("Name", "?"), d.get("Version", "?"), (d.get("Releases") or [{}])[0].get("Version", "?"))
           for d in devs if d.get("Releases")]
    if not ups:
        return Result(OK, _("Firmware is up to date"),
                      _("Checked with LVFS, the Linux firmware service used by Dell, Lenovo, HP, "
                        "Logitech and others."),
                      Fix(_("Refresh list"), ["fwupdmgr", "refresh", "--force"]))
    lines = "\n".join(f"{n}: {a} → {b}" for n, a, b in ups[:5])
    tool = (Fix(_("Open Firmware app"), ["gnome-firmware"]) if have("gnome-firmware") else
            Fix(_("Update firmware"), ["fwupdmgr", "update", "-y", "--no-reboot-check"],
                explain=_("Don't turn off the computer or unplug anything while it updates. "
                          "Some updates finish after a restart.")))
    return Result(WARN, _("{} firmware update(s) available").format(len(ups)), lines, tool)


# ---------- hardware that isn't on LVFS: show version + known-bad firmware ----------

# Firmware versions known to destroy or degrade the drive.  (model substring, minimum good version)
KNOWN_BAD = [("Samsung SSD 980 PRO", "5B2QGXA7"), ("Samsung SSD 990 PRO", "1B2QJXD7")]


def _support(q):
    from urllib.parse import quote
    return "https://duckduckgo.com/?q=" + quote(q + " firmware update")


def manual_firmware():
    res = []
    for d in sorted(glob.glob("/sys/class/nvme/nvme*")):
        model, fw = read(f"{d}/model").strip(), read(f"{d}/firmware_rev").strip()
        if not model:
            continue
        bad = next((good for m, good in KNOWN_BAD if m in model and fw < good), None)
        if bad:
            res.append(Result(FAIL, _("{} has dangerous firmware ({})").format(model, fw),
                              _("This version is known to wear out or break the drive. Update to {} or "
                                "newer with the manufacturer's tool now, and back up first.").format(bad)
                              , Fix(_("Find update"), ["xdg-open", _support(model)])))
        else:
            res.append(Result(INFO, _("{}: firmware {}").format(model, fw),
                              _("Not covered by LVFS – updates come from the manufacturer."),
                              Fix(_("Find update"), ["xdg-open", _support(model)])))
    vendor, board = read("/sys/class/dmi/id/board_vendor"), read("/sys/class/dmi/id/board_name")
    bios, date = read("/sys/class/dmi/id/bios_version"), read("/sys/class/dmi/id/bios_date")
    if board:
        try:
            m, dd, y = (int(x) for x in date.split("/"))
            old = (time.time() - time.mktime((y, m, dd, 0, 0, 0, 0, 0, -1))) > 2 * 365 * 86400
        except ValueError:
            old = False
        res.append(Result(WARN if old else INFO, _("BIOS {} ({})").format(bios, date),
                          (_("Your BIOS is over two years old. Newer versions fix bugs and security holes.") + " "
                           if old else "") + f"{vendor} {board}",
                          Fix(_("Find update"), ["xdg-open", _support(f"{vendor} {board} BIOS")])))
    return res


recipe(Recipe("drivers", "application-x-firmware-symbolic", _("Drivers & firmware"),
              _("Missing drivers, firmware updates"),
              ["driver", "drivers", "firmware", "bios", "nvidia", "wifi", "wi-fi", "update",
               "drivrutin", "drivrutiner", "uppdatering"],
              [nvidia, network_cards, missing_firmware, firmware_updates, manual_firmware]))
