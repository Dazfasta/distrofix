"""'Report a problem': the system info and what Distrofix found, shown in the window before it is sent."""
import getpass, os, platform, re, subprocess

import core

MAX_BODY = 6000          # enough for a full report
MARK = {core.FAIL: "❌", core.WARN: "⚠️", core.INFO: "ℹ️", core.OK: "✅"}


def _os_name():
    for line in core.read("/etc/os-release").splitlines():
        if line.startswith("PRETTY_NAME="):
            return line.split("=", 1)[1].strip('"')
    return "unknown"


def _gpus():
    try:
        out = subprocess.run(["lspci"], capture_output=True, text=True, timeout=2).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    return [re.sub(r"^\S+\s+[^:]+:\s*", "", l) for l in out.splitlines()
            if re.search(r"VGA|3D controller|Display controller", l)]


def _private(text):
    """Hide the person's user name and home folder before anything leaves the computer."""
    home, user = os.path.expanduser("~"), getpass.getuser()
    text = text.replace(home, "~")
    return re.sub(r"\b%s\b" % re.escape(user), "<user>", text) if len(user) > 2 else text


def system_info(version):
    desk = os.environ.get("XDG_CURRENT_DESKTOP", "?")
    session = os.environ.get("XDG_SESSION_TYPE", "?")
    lines = [f"- Distrofix {version}", f"- {_os_name()}", f"- Kernel {platform.release()}",
             f"- Desktop: {desk} ({session})", f"- Language: {os.environ.get('LANG', '?')}"]
    lines += [f"- Graphics: {g}" for g in _gpus()]
    return "\n".join(lines)


def text(version, recipe=None, results=None):
    """-> what is sent along with the person's own words. recipe/results: the card the person was looking at."""
    body = [f"Problem: {recipe.title}" if recipe else "Problem", system_info(version)]
    if results:
        body += ["", "What Distrofix found:"]
        for r, res in results:
            for x in res:
                if x.status in (core.FAIL, core.WARN) or recipe:
                    body.append(f"- {MARK.get(x.status, '-')} {x.title}" + (f" – {x.detail}" if x.detail else ""))
    out = _private("\n".join(body))
    return out[:MAX_BODY] + "\n…" if len(out) > MAX_BODY else out
