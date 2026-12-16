"""Core: the check/fix model, command helpers and the recipe registry.

A *recipe* is one problem a beginner can pick ("No sound").  It is a list of
*checks*.  Each check looks at the computer and returns a Result: ok / warn / fail,
a plain-language explanation and, if we know how, a Fix (a button).

Recipes never change anything on their own – only when the user presses Fix."""
import os, shutil, subprocess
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

    def run(self):
        out = []
        for chk in self.checks:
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


def run_fix(fix):
    """Run a Fix.  Returns (ok, output)."""
    cmd = list(fix.cmd)
    if fix.root and os.geteuid() != 0:
        if not have("pkexec"):
            return False, _("pkexec is missing, so admin fixes can't run.")
        cmd = ["pkexec"] + cmd
    code, out = sh(cmd, timeout=600)
    return code == 0, out


def human(nbytes):
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if nbytes < 1024 or unit == "TB":
            return f"{nbytes:.0f} {unit}" if unit == "B" else f"{nbytes:.1f} {unit}"
        nbytes /= 1024
