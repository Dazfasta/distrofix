"""User settings (~/.config/distrofix/settings.json) and the daily background check."""
import json, os, subprocess, sys

CONF = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "distrofix")
FILE = os.path.join(CONF, "settings.json")
UNIT_DIR = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "systemd", "user")
UNIT = "distrofix-check"
DEFAULTS = {"theme": "system", "language": "system", "background": False,
            "width": 960, "height": 720, "maximized": False}


def load():
    try:
        with open(FILE) as f:
            return {**DEFAULTS, **json.load(f)}
    except (OSError, ValueError):
        return dict(DEFAULTS)


def save(s):
    os.makedirs(CONF, exist_ok=True)
    tmp = FILE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(s, f, indent=2)
    os.replace(tmp, FILE)


def set_background(on):
    """Turn the once-a-day check (systemd user timer) on or off."""
    svc, tim = os.path.join(UNIT_DIR, f"{UNIT}.service"), os.path.join(UNIT_DIR, f"{UNIT}.timer")
    if on:
        os.makedirs(UNIT_DIR, exist_ok=True)
        app = os.path.abspath(os.path.join(os.path.dirname(__file__), "app.py"))
        with open(svc, "w") as f:
            f.write(f"[Unit]\nDescription=Distrofix daily check\n\n[Service]\nType=oneshot\n"
                    f"ExecStart={sys.executable} -I {app} --notify\n")
        with open(tim, "w") as f:
            f.write("[Unit]\nDescription=Distrofix daily check\n\n[Timer]\nOnCalendar=daily\n"
                    "RandomizedDelaySec=1h\nPersistent=true\n\n[Install]\nWantedBy=timers.target\n")
        subprocess.run(["systemctl", "--user", "daemon-reload"])
        subprocess.run(["systemctl", "--user", "enable", "--now", f"{UNIT}.timer"])
    else:
        subprocess.run(["systemctl", "--user", "disable", "--now", f"{UNIT}.timer"],
                       stderr=subprocess.DEVNULL)
        for f in (svc, tim):
            if os.path.exists(f):
                os.remove(f)
        subprocess.run(["systemctl", "--user", "daemon-reload"])
