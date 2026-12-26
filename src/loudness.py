"""The volume slider of one sound card, stronger at low levels.  Used by the "No sound" page; also a command of its own:

    python3 -I loudness.py on|off DEVICE-NAME

Linux turns the sound down much more than Windows does at the same percentage, so 20% can seem silent.
PipeWire can read a table that says how loud each step of the card's own volume is.  This writes such a table with
every step a little "quieter" than it is, so the same percentage picks a higher step.  100% stays the card's own
maximum: nothing is amplified, no program sits between, and the sound itself is not touched.
Two small files in your own ~/.config, removed again by "off"."""
import json, os, re, subprocess, sys, time

CURVE = 0.6                       # 1 = as before.  50% goes from -18 dB to -11 dB, 20% from -42 dB to -25 dB
BASE = "/usr/share/alsa-card-profile/mixer/profile-sets/"
CONF = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
SINK = "@DEFAULT_AUDIO_SINK@"


def sh(*cmd, timeout=10):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env={**os.environ, "LC_ALL": "C"})
        return p.stdout if p.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        return ""


def files(name):
    """(the table, the rule that points at it) for a sound card."""
    slug = "distrofix-" + re.sub(r"[^A-Za-z0-9_-]+", "_", name)
    return (f"{CONF}/alsa-card-profile/mixer/profile-sets/{slug}.conf",
            f"{CONF}/wireplumber/wireplumber.conf.d/51-{slug}.conf")


def table(contents):
    """`amixer contents` -> (volume control, its table), or None when the card has no volume of its own that we understand."""
    found = {}
    for block in re.split(r"(?m)^(?=numid=)", contents):
        n = re.search(r"iface=MIXER,name='(Master|PCM) Playback Volume'(?!,index)", block)
        top = re.search(r"type=INTEGER,.*?min=0,max=(\d+)", block)
        if not n or not top or int(top[1]) < 10:
            continue
        top = int(top[1])
        span = re.search(r"dBminmax(mute)?-min=(-?[\d.]+)dB,max=(-?[\d.]+)dB", block)
        scale = re.search(r"dBscale-min=(-?[\d.]+)dB,step=([\d.]+)dB,mute=(\d)", block)
        if span:
            depth, mute = float(span[3]) - float(span[2]), bool(span[1])
        elif scale:
            depth, mute = float(scale[2]) * top, scale[3] == "1"
        else:
            continue
        if not 20 <= depth <= 130 or depth / top > 2:          # nonsense from the driver, or steps so big that you hear them
            continue
        first = 1 if mute else 0
        found[n[1]] = f"{first}:{-depth * (top - first) / top / CURVE:.2f} {top}:0"
    for n in ("Master", "PCM"):
        if n in found:
            return n, found[n]
    return None


def new_enough():
    """The rule file needs WirePlumber 0.5."""
    m = re.search(r"libwireplumber (\d+)\.(\d+)", sh("wireplumber", "--version"))
    return bool(m) and (int(m[1]), int(m[2])) >= (0, 5)


def card():
    """The sound card you hear now: {name, title, state: "on" | "off" | None (can't be changed), ours}."""
    m = re.search(r'device\.id = "(\d+)"', sh("wpctl", "inspect", SINK))
    if not m:
        return None
    try:
        info = next(o for o in json.loads(sh("pw-dump", m[1]) or "[]") if o.get("type") == "PipeWire:Interface:Device")["info"]
    except (StopIteration, KeyError, ValueError):
        return None
    p = info.get("props") or {}
    cur = ((info.get("params") or {}).get("Profile") or [{}])[0].get("name", "")
    c = {"name": p.get("device.name", ""), "title": p.get("device.description") or p.get("device.name", ""), "state": None, "ours": False}
    if p.get("device.api") != "alsa" or not c["name"] or '"' in c["name"] or not cur.startswith("output:"):
        return c
    c["ours"] = os.path.exists(files(c["name"])[1])
    base = os.path.basename(p.get("device.profile-set") or "default.conf")
    mine = f"{CONF}/alsa-card-profile/mixer/profile-sets/{base}"
    c["base"] = mine if os.path.exists(mine) else BASE + base
    try:
        text = open(c["base"]).read()
    except OSError:
        return c
    if re.search(r"(?m)^\[DecibelFix", text):
        c["state"] = "on"
    elif new_enough():
        c["table"] = table(sh("amixer", "-c", str(p.get("api.alsa.card", "")), "contents"))
        c["state"] = "off" if c["table"] else None
    return c


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".new", "w") as f:
        f.write(text)
    os.replace(path + ".new", path)


def remove(name):
    for f in files(name):
        if os.path.exists(f):
            os.remove(f)


def volume():
    m = re.search(r"Volume:\s*([\d.]+)(.*)", sh("wpctl", "get-volume", SINK))
    return (float(m[1]), "MUTED" in m[2]) if m else (None, False)


def restart(name, vol):
    """Muted all the way, so nothing can come out loud: the new level is saved first, then the sound comes back with it."""
    sh("wpctl", "set-volume", SINK, f"{vol:.3f}")
    time.sleep(3)                                              # WirePlumber saves the level after a moment
    sh("systemctl", "--user", "restart", "wireplumber")
    for _i in range(50):
        time.sleep(.2)
        c = card()
        if c and c["name"] == name:
            sh("wpctl", "set-volume", SINK, f"{vol:.3f}")
            return c
    return None


def switch(on, name):
    c = card()
    if not c or c["name"] != name or c["state"] != ("off" if on else "on") or (not on and not c["ours"]):
        return "The sound card has changed. Check again."
    vol, muted = volume()
    if vol is None:
        return "The volume could not be read."
    new = vol if vol > 1 else vol ** (1 / CURVE if on else CURVE)      # as loud as before
    sh("wpctl", "set-mute", SINK, "1")
    try:
        if on:
            pics, rule = files(name)
            write(pics, open(c["base"]).read() + f"\n# Added by Distrofix: the volume slider is stronger at low levels\n[DecibelFix {c['table'][0]}]\ndb-values = {c['table'][1]}\n")
            write(rule, "# Added by Distrofix: the volume slider is stronger at low levels. Delete this file and restart to undo.\n"
                        f'monitor.alsa.rules = [\n  {{ matches = [ {{ device.name = "{name}" }} ]\n'
                        f'    actions = {{ update-props = {{ device.profile-set = "{os.path.basename(pics)}" }} }} }}\n]\n')
        else:
            remove(name)
        after = restart(name, new)
        if not after or after["state"] != ("on" if on else "off"):
            if on:                                              # it did not take: everything back as it was
                remove(name)
                restart(name, vol)
            return "It did not work on this sound card. Everything is as it was." if on else "The sound card did not come back. Restart the computer."
    finally:
        if not muted:
            sh("wpctl", "set-mute", SINK, "0")
    return None


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("on", "off"):
        sys.exit(__doc__)
    sys.exit(switch(sys.argv[1] == "on", sys.argv[2]))
