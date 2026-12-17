"""'Report a problem': opens a new GitHub issue with the system info and what Distrofix found filled in.
Nothing is sent by Distrofix itself – the person sees and can edit everything on GitHub before posting."""
import getpass, os, platform, re, subprocess, urllib.parse

import core

REPO = "Dazfasta/distrofix"
MAX_BODY = 6000          # GitHub refuses very long URLs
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


def url(version, recipe=None, results=None):
    """-> the GitHub 'new issue' address. recipe/results: the card the person was looking at."""
    title = f"Problem: {recipe.title}" if recipe else "Problem: "
    body = ["### What happened?", "<!-- Write in your own words what is wrong. Any language is fine. -->", "", "",
            "### My computer", system_info(version)]
    if results:
        body += ["", f"### What Distrofix found ({recipe.title if recipe else 'all checks'})"]
        for r, res in results:
            for x in res:
                if x.status in (core.FAIL, core.WARN) or recipe:
                    body.append(f"- {MARK.get(x.status, '-')} {x.title}" + (f" – {x.detail}" if x.detail else ""))
    text = _private("\n".join(body))
    if len(text) > MAX_BODY:
        text = text[:MAX_BODY] + "\n…"
    return f"https://github.com/{REPO}/issues/new?" + urllib.parse.urlencode(
        {"title": _private(title), "body": text}, quote_via=urllib.parse.quote)
