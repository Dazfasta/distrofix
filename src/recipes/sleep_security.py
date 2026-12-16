"""Sleep problems and security / updates / backups."""
import os, re
from core import Recipe, Result, Fix, OK, WARN, FAIL, INFO, recipe, sh, have, read, distro
from i18n import _

# ---------- sleep (NVIDIA is the usual suspect) ----------

INITRAMFS = {"arch": "mkinitcpio -P", "debian": "update-initramfs -u", "fedora": "dracut -f",
             "suse": "dracut -f"}


def nvidia_sleep():
    if not os.path.isdir("/sys/module/nvidia"):
        return None
    params = read("/proc/driver/nvidia/params")
    preserve = re.search(r"PreserveVideoMemoryAllocations:\s*(\d)", params)
    svcs = ["nvidia-suspend", "nvidia-resume", "nvidia-hibernate"]
    off = [s for s in svcs if sh(["systemctl", "is-enabled", f"{s}.service"])[1] != "enabled"]
    notifiers = re.search(r"UseKernelSuspendNotifiers:\s*(\d)", params)
    # New drivers (575+) handle sleep through the kernel by themselves
    if (notifiers and notifiers.group(1) == "1") or (preserve and preserve.group(1) in "12" and not off):
        return Result(OK, _("NVIDIA is set up for sleep"))
    cmd = ("echo 'options nvidia NVreg_PreserveVideoMemoryAllocations=1' > /etc/modprobe.d/distrofix-nvidia-sleep.conf"
           f" && systemctl enable {' '.join(s + '.service' for s in svcs)}"
           f" && {INITRAMFS.get(distro(), 'true')}")
    return Result(FAIL, _("NVIDIA isn't set up for sleep"),
                  _("Without this, the screen often stays black or glitchy after waking up."),
                  Fix(_("Fix sleep"), ["sh", "-c", cmd], root=True,
                      explain=_("Tells the NVIDIA driver to save graphics memory before sleeping and turns "
                                "on NVIDIA's sleep helpers. Restart afterwards.")))


def last_wake():
    _c, out = sh(["journalctl", "-b", "--no-pager", "-o", "cat", "-g", "PM: (suspend exit|resume|.*failed)"],
                 timeout=20)
    fails = [l for l in out.splitlines() if "fail" in l.lower()]
    if fails:
        return Result(WARN, _("The last sleep had errors"), fails[-1][:160])
    return None


# ---------- security ----------


def firewall():
    for svc, tool in (("ufw", "ufw"), ("firewalld", "firewall-cmd")):
        if have(tool):
            if sh(["systemctl", "is-active", svc])[1] == "active":
                return Result(OK, _("Firewall is on"))
            cmd = ["sh", "-c", "systemctl enable --now ufw && ufw --force enable"] if svc == "ufw" else \
                  ["systemctl", "enable", "--now", "firewalld"]
            return Result(WARN, _("Firewall is off"),
                          _("A firewall blocks other computers from reaching yours. Turn it on, "
                            "especially on public Wi-Fi."),
                          Fix(_("Turn on"), cmd, root=True,
                              explain=_("Turns on the firewall. Games, Steam and browsing keep working.")))
    from core import install_cmd
    cmd = install_cmd(["ufw"])
    return Result(INFO, _("No firewall installed"),
                  _("A firewall blocks other computers from reaching yours, especially on public Wi-Fi."),
                  Fix(_("Install and turn on"), ["sh", "-c", " ".join(cmd) + " && systemctl enable --now ufw && ufw --force enable"],
                      root=True, explain=_("Installs the firewall 'ufw' and turns it on. Games, Steam and "
                                           "browsing keep working.")) if cmd else None)


def updates():
    from core import update_cmd, immutable
    fam = distro()
    n = 0
    if immutable():
        if not have("rpm-ostree"):
            return None   # SteamOS updates itself from its own settings
        code, out = sh(["rpm-ostree", "upgrade", "--check"], timeout=120)
        n = 1 if code == 0 and "AvailableUpdate" in out else 0
    elif fam == "arch" and have("checkupdates"):
        code, out = sh(["checkupdates"], timeout=90)
        n = len(out.splitlines()) if code == 0 else 0
    elif fam == "debian":
        _c, out = sh(["apt", "list", "--upgradable"], timeout=60)
        n = max(0, len(out.splitlines()) - 1)
    elif fam == "fedora":
        code, out = sh(["dnf", "-q", "check-update"], timeout=120)
        n = len([l for l in out.splitlines() if l.strip()]) if code == 100 else 0
    elif fam == "suse":
        _c, out = sh(["zypper", "--non-interactive", "-q", "list-updates"], timeout=120)
        n = len([l for l in out.splitlines() if l.startswith("v ")])
    else:
        return None
    if not n:
        return Result(OK, _("System is up to date"))
    cmd = update_cmd()
    return Result(WARN if n < 50 else FAIL, _("{} update(s) waiting").format(n),
                  _("Updates fix security holes and bugs."),
                  Fix(_("Update now"), cmd, root=True,
                      explain=_("Installs all updates. It can take a few minutes – don't turn off the "
                                "computer. Restart afterwards if the kernel or drivers were updated."))
                  if cmd else None)


def snapshots():
    _c, fs = sh(["findmnt", "-no", "FSTYPE", "/"])
    tools = [t for t in ("timeshift", "snapper") if have(t)]
    if tools:
        return Result(OK, _("System snapshots are available ({})").format(tools[0]))
    from core import install_cmd, immutable
    if immutable():
        return Result(OK, _("Your system keeps the previous version automatically"),
                      _("You can pick it in the boot menu if an update breaks something."))
    inst = install_cmd(["timeshift"])
    return Result(WARN, _("No system snapshots"),
                  _("Snapshots let you roll the whole system back if an update breaks it. "
                    "Timeshift is the easiest.") + (" " + _("Your disk (btrfs) supports instant snapshots.")
                                                   if fs.strip() == "btrfs" else ""),
                  Fix(_("Install Timeshift"), inst, root=True,
                      explain=_("Installs Timeshift. Open it afterwards to pick where snapshots go."))
                  if inst else None)


def remote_login():
    if sh(["systemctl", "is-active", "sshd"])[1] == "active" or sh(["systemctl", "is-active", "ssh"])[1] == "active":
        return Result(INFO, _("Remote login (SSH) is on"),
                      _("Others can log in over the network with your password. Turn it off if you don't use it."),
                      Fix(_("Turn off"), ["sh", "-c", "systemctl disable --now sshd 2>/dev/null; "
                                                      "systemctl disable --now ssh 2>/dev/null; true"], root=True))
    return None


recipe(Recipe("sleep", "weather-clear-night-symbolic", _("Sleep & wake"),
              _("Black screen after sleep"),
              ["sleep", "suspend", "wake", "resume", "hibernate", "black", "lid",
               "vila", "viloläge", "vaknar", "svart"],
              [nvidia_sleep, last_wake]))

recipe(Recipe("security", "security-high-symbolic", _("Safety & updates"),
              _("Updates, firewall, backups"),
              ["security", "safe", "update", "updates", "firewall", "backup", "snapshot", "virus",
               "säkerhet", "uppdatering", "brandvägg", "säkerhetskopia"],
              [updates, firewall, snapshots, remote_login]))
