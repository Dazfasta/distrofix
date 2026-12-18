"""Just installed Linux: the things people usually do in the terminal on day one."""
import os, re
from core import (Recipe, Result, Fix, OK, WARN, INFO, recipe, sh, read, have, distro,
                  install_cmd, immutable, in_container)
from i18n import _

FLATHUB = "https://dl.flathub.org/repo/flathub.flatpakrepo"
MSR = "e3c9e316-0b5c-4db8-817d-f92df00215ae"   # partition type Windows always creates


def flathub():
    """Flathub is the app store most Linux apps live in. Fedora, Ubuntu and others leave it out."""
    if have("flatpak") and "flathub" in sh(["flatpak", "remotes", "--columns=name"])[1].split():
        return Result(OK, _("App store (Flathub) is on"))
    add = ["flatpak", "remote-add", "--if-not-exists", "flathub", FLATHUB]
    if have("flatpak"):
        fix = Fix(_("Turn on"), add, root=True)
    else:
        cmd = install_cmd(["flatpak"])
        fix = Fix(_("Turn on"), ["sh", "-c", " ".join(cmd) + " && " + " ".join(add)], root=True) if cmd else None
    return Result(WARN, _("The big app store (Flathub) is off"),
                  _("Most Linux apps – Discord, Spotify, OBS, Steam – are on Flathub."), fix)


def codecs():
    """Videos and music that won't play: the usual day-one problem."""
    if not have("gst-inspect-1.0"):
        return None
    if sh(["gst-inspect-1.0", "avdec_h264"])[0] == 0:
        return Result(OK, _("Video and music formats are installed"))
    fam = distro()
    if fam == "fedora" and not immutable():
        rel = "$(rpm -E %fedora)"
        cmd = ["sh", "-c",
               "dnf install -y https://mirrors.rpmfusion.org/free/fedora/rpmfusion-free-release-" + rel +
               ".noarch.rpm https://mirrors.rpmfusion.org/nonfree/fedora/rpmfusion-nonfree-release-" + rel +
               ".noarch.rpm && dnf swap -y ffmpeg-free ffmpeg --allowerasing && "
               "dnf install -y gstreamer1-plugin-libav gstreamer1-plugins-ugly"]
    elif fam == "suse" and "Tumbleweed" in read("/etc/os-release"):
        cmd = ["sh", "-c", "zypper --non-interactive ar -cfp 90 "
               "https://ftp.gwdg.de/pub/linux/misc/packman/suse/openSUSE_Tumbleweed/ packman; "
               "zypper --non-interactive --gpg-auto-import-keys dup --from packman --allow-vendor-change"]
    else:
        pk = {"arch": ["gst-libav", "gst-plugins-ugly", "gst-plugins-bad"],
              "debian": ["gstreamer1.0-libav", "gstreamer1.0-plugins-ugly", "gstreamer1.0-plugins-bad"]}.get(fam)
        cmd = install_cmd(pk) if pk else None
    return Result(WARN, _("Some videos and music won't play"),
                  _("Formats like MP4 (H.264) and MP3 need extra codecs that most distros leave out."),
                  Fix(_("Install codecs"), cmd, root=True,
                      explain=_("Installs the missing video and music formats.")) if cmd else None)


def steam():
    if have("steam") or os.path.isdir(os.path.expanduser("~/.var/app/com.valvesoftware.Steam")):
        return Result(OK, _("Steam is installed"))
    return Result(INFO, _("Steam isn't installed"), _("Thousands of Windows games run on Linux through Steam."),
                  Fix(_("Install Steam"), ["flatpak", "install", "-y", "--user", "flathub",
                                           "com.valvesoftware.Steam"], confirm=False)
                  if have("flatpak") else None)


def multilib():
    """Arch: Steam and Wine need the 32-bit repository, which is off after installing."""
    if distro() != "arch" or not os.path.exists("/etc/pacman.conf"):
        return None
    if re.search(r"^\[multilib\]", read("/etc/pacman.conf"), re.M):
        return Result(OK, _("32-bit programs can be installed"))
    return Result(WARN, _("32-bit programs can't be installed"), _("Steam and Wine need them."),
                  Fix(_("Turn on"), ["sh", "-c", "sed -i '/^#\\[multilib\\]/,+1 s/^#//' /etc/pacman.conf && pacman -Sy"],
                      root=True, explain=_("Turns on the 'multilib' repository in /etc/pacman.conf.")))


def windows_clock():
    """Dual boot: Windows shows the wrong time after you've used Linux."""
    _c, out = sh(["lsblk", "-rno", "PARTTYPE"])
    if MSR not in out:
        return None
    if "LocalRTC=yes" in sh(["timedatectl", "show", "-p", "LocalRTC"])[1]:
        return Result(OK, _("Windows and Linux agree on the time"))
    return Result(WARN, _("Windows will show the wrong time"),
                  _("Windows and Linux store the clock differently, so Windows is hours off after you've used Linux."),
                  Fix(_("Fix the clock"), ["timedatectl", "set-local-rtc", "1", "--adjust-system-clock"], root=True,
                      explain=_("Makes Linux store the time the way Windows does.")))


def trim():
    ssd = any(read(f"/sys/block/{d}/queue/rotational") == "0"
              for d in os.listdir("/sys/block") if not d.startswith(("loop", "zram", "ram")))
    if not ssd or not have("fstrim") or in_container():
        return None
    if sh(["systemctl", "is-enabled", "fstrim.timer"])[1] == "enabled":
        return Result(OK, _("SSD upkeep is on"))
    return Result(WARN, _("SSD upkeep is off"), _("Without it the SSD slowly gets slower."),
                  Fix(_("Turn on"), ["systemctl", "enable", "--now", "fstrim.timer"], root=True,
                      explain=_("Tidies the SSD once a week.")))


def swap():
    if in_container():
        return None
    if len(read("/proc/swaps").splitlines()) > 1:
        return Result(OK, _("Memory overflow (swap) is set up"))
    pk = "systemd-zram-generator" if distro() == "debian" else "zram-generator"
    cmd = install_cmd([pk])
    return Result(WARN, _("No swap – programs can crash when memory runs out"),
                  _("Compressed memory (zram) gives extra room without using the disk."),
                  Fix(_("Turn on"), ["sh", "-c", " ".join(cmd) + " && printf '[zram0]\\nzram-size = ram / 2\\n' "
                                     "> /etc/systemd/zram-generator.conf && systemctl daemon-reload && "
                                     "systemctl start systemd-zram-setup@zram0"], root=True,
                      explain=_("Sets up compressed memory (zram), half the size of your RAM."))
                  if cmd else None)


ZSWAP = "/sys/module/zswap/parameters/enabled"


def _zswap_fix(label, on, explain):
    v = "Y" if on else "N"
    return Fix(label, ["sh", "-c", f"echo {v} > {ZSWAP} && "
                       f"printf 'w {ZSWAP} - - - - {v}\\n' > /etc/tmpfiles.d/zswap.conf"], root=True, explain=explain,
               undo=["sh", "-c", f"echo {'N' if on else 'Y'} > {ZSWAP}; rm -f /etc/tmpfiles.d/zswap.conf"])


def zswap():
    """zswap compresses memory on its way to a swap partition or file. With zram it only doubles the work."""
    if in_container() or not os.path.exists(ZSWAP):
        return None
    rows = [l.split() for l in read("/proc/swaps").splitlines()[1:] if l.strip()]
    zram = any("zram" in r[0] for r in rows)
    disk = any("zram" not in r[0] for r in rows)
    on = read(ZSWAP).strip().upper() in ("Y", "1")
    if zram and on:
        return Result(WARN, _("zswap and zram are both on"),
                      _("Memory gets compressed twice, which wastes processor time. With zram, zswap should be off."),
                      _zswap_fix(_("Turn off zswap"), False,
                                 _("Turns zswap off now and at every start (/etc/tmpfiles.d/zswap.conf).")))
    if not disk or zram:
        return None                      # no disk swap: the swap check above handles it
    if on:
        return Result(OK, _("Compressed swap cache (zswap) is on"))
    return Result(WARN, _("Swap writes straight to the disk"),
                  _("zswap compresses memory before it goes to the swap on your disk – faster, and easier on the SSD."),
                  _zswap_fix(_("Turn on"), True,
                             _("Turns zswap on now and at every start (/etc/tmpfiles.d/zswap.conf).")))


recipe(Recipe("setup", "starred-symbolic", _("Just installed Linux"),
              _("Everything people usually do in the terminal"),
              ["new", "install", "setup", "codec", "video", "mp4", "flathub", "app store", "steam", "clock",
               "time", "dual boot", "swap", "zram", "zswap", "ny", "nyinstallerat", "klocka", "tid"],
              [flathub, codecs, multilib, steam, windows_clock, trim, swap, zswap]))
