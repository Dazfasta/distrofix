"""Core: the check/fix model, command helpers and the recipe registry.

A *recipe* is one problem a beginner can pick ("No sound").  It is a list of
*checks*.  Each check looks at the computer and returns a Result: ok / warn / fail,
a plain-language explanation and, if we know how, a Fix (a button).

Recipes never change anything on their own – only when the user presses Fix."""
import os, re, shutil, subprocess
from dataclasses import dataclass, field
from i18n import _

OK, WARN, FAIL, INFO = "ok", "warn", "fail", "info"


@dataclass
class Fix:
    label: str                 # button text, e.g. "Unmute"
    cmd: list                  # command to run
    root: bool = False         # needs admin rights (runs through pkexec)
    explain: str = ""          # shown before running, in plain words
    confirm: bool = True       # False = harmless (open a website/app), run without asking
    action: str = ""           # in-app flow instead of a command (e.g. "bios")


@dataclass
class Result:
    status: str
    title: str
    detail: str = ""
    fix: Fix | None = None


@dataclass
class Recipe:
    id: str
    icon: str                  # symbolic icon name
    title: str
    subtitle: str
    keywords: list = field(default_factory=list)   # for the search box (any language)
    checks: list = field(default_factory=list)     # functions returning Result or [Result]
    live: object = None        # cheap function; while the page is open, re-check only when its answer changes

    def run(self, on_step=None):
        out = []
        for i, chk in enumerate(self.checks):
            if on_step:
                on_step(i, len(self.checks))
            try:
                r = chk()
            except Exception as e:  # a broken check must never crash the app
                r = Result(INFO, _("Could not run a check"), f"{chk.__name__}: {e}")
            if r is None:
                continue
            out.extend(r if isinstance(r, list) else [r])
        return out


RECIPES = []


def recipe(r):
    RECIPES.append(r)
    return r


# ---------- helpers ----------

def have(prog):
    return shutil.which(prog) is not None


def sh(cmd, timeout=10):
    """Run a command, return (exit code, stdout).  Never raises."""
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return p.returncode, p.stdout.strip()
    except (OSError, subprocess.TimeoutExpired) as e:
        return 127, str(e)


def read(path, default=""):
    try:
        with open(path) as f:
            return f.read().strip()
    except OSError:
        return default


def distro():
    """Return the package family: arch, debian, fedora, suse or unknown."""
    rel = read("/etc/os-release")
    ids = ""
    for line in rel.splitlines():
        if line.startswith(("ID=", "ID_LIKE=")):
            ids += " " + line.split("=", 1)[1].strip('"')
    for fam, keys in (("arch", ("arch",)), ("debian", ("debian", "ubuntu")),
                      ("fedora", ("fedora", "rhel")), ("suse", ("suse",))):
        if any(k in ids.split() for k in keys):
            return fam
    return "unknown"


def in_container():
    return os.path.exists("/run/.containerenv") or os.path.exists("/.dockerenv")


def immutable():
    """Bazzite, SteamOS, Silverblue, Kinoite … – the system part is read-only."""
    return os.path.exists("/run/ostree-booted") or read("/etc/os-release").find("ID=steamos") >= 0


INSTALL = {"arch": ["pacman", "-S", "--needed", "--noconfirm"],
           "debian": ["apt-get", "install", "-y"],
           "fedora": ["dnf", "install", "-y"],
           "suse": ["zypper", "--non-interactive", "install"]}


def install_cmd(pkgs):
    """Command that installs packages on this distro, or None if we can't."""
    if immutable():
        if os.path.exists("/run/ostree-booted") and have("rpm-ostree"):
            return ["rpm-ostree", "install", "--idempotent", "--apply-live"] + list(pkgs)
        return None
    base = INSTALL.get(distro())
    return base + list(pkgs) if base else None


def update_cmd():
    if immutable():
        return ["rpm-ostree", "upgrade"] if have("rpm-ostree") else None
    return {"arch": ["pacman", "-Syu", "--noconfirm"],
            "debian": ["sh", "-c", "apt-get update && apt-get -y upgrade"],
            "fedora": ["dnf", "-y", "upgrade"],
            "suse": ["zypper", "--non-interactive", "update"]}.get(distro())


def to_bios_fix():
    return Fix(_("Restart into BIOS"), ["systemctl", "reboot", "--firmware-setup"],
               explain=_("Restarts the computer straight into the BIOS settings. Save your work first."))


def run_fix(fix):
    """Run a Fix without progress.  Returns (ok, output)."""
    return run_fix_stream(fix, lambda *_a: None)


PROGRESS = [re.compile(r"(\d{1,3})(?:[.,]\d+)?\s?%"),              # 42%  /  42.5 %
            re.compile(r"\((\d+)/(\d+)\)")]                          # (3/12) – pacman


def run_fix_stream(fix, on_update):
    """Run a Fix and report progress: on_update(fraction or None, last_line).
    Returns (ok, full_output)."""
    cmd = list(fix.cmd)
    if fix.root and os.geteuid() != 0:
        if not have("pkexec"):
            return False, _("pkexec is missing, so admin fixes can't run.")
        cmd = ["pkexec"] + cmd
    try:
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             env={**os.environ, "LC_ALL": "C", "COLUMNS": "100"})
    except OSError as e:
        return False, str(e)
    log, buf, step = [], b"", None
    while True:
        ch = p.stdout.read(1)
        if not ch:
            break
        if ch in (b"\n", b"\r"):
            line = buf.decode(errors="replace").strip()
            buf = b""
            if not line:
                continue
            if ch == b"\n":
                log.append(line)
            frac = None
            m = PROGRESS[1].search(line)
            if m and int(m.group(2)):
                # pacman: (3/12) package … 45%  → overall progress across packages
                done, total = int(m.group(1)), int(m.group(2))
                pm = PROGRESS[0].search(line)
                part = int(pm.group(1)) / 100 if pm else 0
                frac = min(1, (done - 1 + part) / total)
            else:
                m = PROGRESS[0].search(line)
                if m:
                    frac = min(1, int(m.group(1)) / 100)
            on_update(frac, re.sub(r"[#=\-]{4,}|\[.*?\]", "", line).strip()[:90])
        else:
            buf += ch
    p.wait()
    return p.returncode == 0, "\n".join(log)


def human(nbytes):
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if nbytes < 1024 or unit == "TB":
            return f"{nbytes:.0f} {unit}" if unit == "B" else f"{nbytes:.1f} {unit}"
        nbytes /= 1024
