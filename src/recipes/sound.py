"""No sound / microphone problems (PipeWire + WirePlumber)."""
import os, re
import loudness
from core import Recipe, Result, Fix, OK, WARN, FAIL, INFO, recipe, sh, have, read, distro, install_cmd
from i18n import _

SERVICES = ["pipewire", "pipewire-pulse", "wireplumber"]
RESTART = Fix(_("Restart sound"), ["systemctl", "--user", "restart"] + SERVICES,
              explain=_("Restarts the sound system. Sound cuts out for a second."))


def services():
    if not have("wpctl"):
        return Result(FAIL, _("PipeWire tools are not installed"),
                      _("Your system has no 'wpctl', so it probably doesn't use PipeWire. "
                        "Most modern distros use PipeWire for sound."))
    down = [s for s in SERVICES if sh(["systemctl", "--user", "is-active", s])[1] != "active"]
    if down:
        return Result(FAIL, _("The sound system is not running"),
                      _("Not running: {}").format(", ".join(down)), RESTART)
    return Result(OK, _("The sound system is running"))


def _vol(target):
    code, out = sh(["wpctl", "get-volume", target])
    m = re.search(r"Volume:\s*([\d.]+)", out)
    if code or not m:
        return None, False
    return float(m.group(1)), "MUTED" in out


def _name(target):
    _c, out = sh(["wpctl", "inspect", target])
    m = re.search(r'node\.description = "([^"]+)"', out)
    return m.group(1) if m else ""


def _devices(kind):
    """[(id, name, is_default)] for 'Sinks' or 'Sources' in the Audio section of wpctl status."""
    _c, out = sh(["wpctl", "status"])
    out = out.split("Video")[0]
    sec = re.search(kind + r":\n(.*?)(?:\n\s*│?\s*\n|\n\s*[├└])", out, re.S)
    devs = []
    for line in (sec.group(1).splitlines() if sec else []):
        m = re.search(r"(\*)?\s+(\d+)\.\s+(.+?)\s*(?:\[vol:.*)?$", line)
        if m:
            name = m.group(3).strip()
            if name == "(null)":        # a virtual device without a description – use its technical name
                _c, info = sh(["wpctl", "inspect", m.group(2)])
                n = re.search(r'node\.(?:nick|name) = "([^"]+)"', info)
                if not n:
                    continue
                name = n.group(1)
            devs.append((m.group(2), name, bool(m.group(1))))
    return devs


def _switch(kind):
    """One row per other device, with a button that makes it the default."""
    what = _("Other speakers / headphones") if kind == "Sinks" else _("Other microphone")
    return [Result(INFO, name, what,
                   Fix(_("Use this"), ["wpctl", "set-default", nid], confirm=False))
            for nid, name, default in _devices(kind) if not default]


def output():
    vol, muted = _vol("@DEFAULT_AUDIO_SINK@")
    name = _name("@DEFAULT_AUDIO_SINK@")
    if vol is None or not name or "dummy" in name.lower():
        return Result(FAIL, _("No speakers or headphones found"),
                      _("The computer can't see any sound output. Check the cable or USB, "
                        "then restart sound."), RESTART)
    res = [Result(OK, _("Sound plays through: {}").format(name))]
    if muted:
        res.append(Result(FAIL, _("Your speakers are muted"), "",
                          Fix(_("Unmute"), ["wpctl", "set-mute", "@DEFAULT_AUDIO_SINK@", "0"])))
    elif vol < 0.05:
        res.append(Result(WARN, _("The volume is almost zero ({}%)").format(round(vol * 100)), "",
                          Fix(_("Set to 50%"), ["wpctl", "set-volume", "@DEFAULT_AUDIO_SINK@", "0.5"])))
    else:
        res.append(Result(OK, _("Volume is {}%").format(round(vol * 100))))
    return res + _switch("Sinks")


def mic():
    vol, muted = _vol("@DEFAULT_AUDIO_SOURCE@")
    name = _name("@DEFAULT_AUDIO_SOURCE@")
    if vol is None or not name:
        return Result(WARN, _("No microphone found"),
                      _("Plug in a headset or microphone if you want to talk in games or calls."))
    if muted:
        return Result(FAIL, _("Your microphone is muted ({})").format(name), "",
                      Fix(_("Unmute"), ["wpctl", "set-mute", "@DEFAULT_AUDIO_SOURCE@", "0"]))
    if vol < 0.05:
        return Result(WARN, _("The microphone volume is almost zero"), name,
                      Fix(_("Set to 80%"), ["wpctl", "set-volume", "@DEFAULT_AUDIO_SOURCE@", "0.8"]))
    return [Result(OK, _("Microphone works: {} ({}%)").format(name, round(vol * 100)))] + _switch("Sources")


# ---------- the tricky cases: Bluetooth call mode, cards switched off, PulseAudio fights, missing firmware ----------
def _pw_devices():
    """Sound devices from one `pw-dump` (about 10 ms): [{id, api, name, cur, profiles}]."""
    import json
    code, out = sh(["pw-dump"], timeout=5)
    try:
        objs = json.loads(out) if code == 0 else []
    except ValueError:
        return []
    devs = []
    for o in objs:
        if o.get("type") != "PipeWire:Interface:Device":
            continue
        info = o.get("info") or {}
        p, par = info.get("props") or {}, info.get("params") or {}
        if p.get("media.class") != "Audio/Device":
            continue
        cur = (par.get("Profile") or [{}])[0]
        devs.append({"id": str(o.get("id")), "api": p.get("device.api", ""),
                     "name": p.get("device.description") or p.get("device.nick") or p.get("device.name", "?"),
                     "cur": cur.get("name", ""), "profiles": par.get("EnumProfile") or []})
    return devs


def _best(dev, want):
    """The highest-priority profile of dev whose name passes want(name), that isn't unplugged."""
    ok = [p for p in dev["profiles"] if want(p.get("name", "")) and p.get("available") != "no"]
    return max(ok, key=lambda p: p.get("priority", 0)) if ok else None


def bluetooth():
    if not have("pw-dump"):
        return None
    res = []
    for d in _pw_devices():
        if d["api"] != "bluez5":
            continue
        a2dp = _best(d, lambda n: n.startswith("a2dp"))
        if ("head-unit" in d["cur"] or "handsfree" in d["cur"]) and a2dp:
            res.append(Result(WARN, _("{} is in headset mode – the sound is muffled").format(d["name"]),
                              _("Bluetooth headsets switch to a low-quality mode while their microphone is in use "
                                "(calls, Discord). High quality turns the headset's microphone off until you switch back."),
                              Fix(_("High quality"), ["wpctl", "set-profile", d["id"], str(a2dp["index"])], confirm=False)))
        elif d["cur"].startswith("a2dp"):
            res.append(Result(OK, _("{}: high-quality Bluetooth sound").format(d["name"])))
    return res or None


def cards_off():
    if not have("pw-dump"):
        return None
    res = []
    for d in _pw_devices():
        if d["api"] != "alsa" or d["cur"] != "off":
            continue
        best = _best(d, lambda n: "output" in n)
        if best:
            res.append(Result(WARN, _("{} is turned off").format(d["name"]),
                              _("That is why no sound comes out of it (HDMI, USB headsets and docks are often off)."),
                              Fix(_("Turn on"), ["wpctl", "set-profile", d["id"], str(best["index"])], confirm=False)))
    return res or None


def pulse_conflict():
    if sh(["pgrep", "-x", "pulseaudio"])[0] != 0 or sh(["systemctl", "--user", "is-active", "pipewire-pulse"])[1] != "active":
        return None
    return Result(FAIL, _("Two sound systems are fighting"),
                  _("The old PulseAudio runs next to PipeWire, so programs lose their sound or pick the wrong one."),
                  Fix(_("Turn off PulseAudio"), ["sh", "-c", "systemctl --user mask --now pulseaudio.service "
                                                 "pulseaudio.socket; systemctl --user restart pipewire-pulse"],
                      explain=_("Turns the old PulseAudio off for good, so only PipeWire plays sound."),
                      undo=["systemctl", "--user", "unmask", "pulseaudio.service", "pulseaudio.socket"]))


def low_volume():
    """The slider is almost silent at low levels: a table for the card's own volume, no program in between (loudness.py)."""
    if not have("wpctl") or not have("pw-dump"):
        return None
    c = loudness.card()
    if not c or not c["state"]:
        return None
    run = ["python3", "-I", os.path.abspath(loudness.__file__)]
    on, off = run + ["on", c["name"]], run + ["off", c["name"]]
    if c["state"] == "on":
        return Result(OK, _("The volume slider is stronger at low levels"), c["title"],
                      Fix(_("Put back"), off, undo=on, explain=_("The volume slider works as it did before. "
                          "The sound is gone for a few seconds.")) if c["ours"] else None)
    return Result(INFO, _("Almost silent at low volume?"),
                  _("Linux turns the sound down more than Windows does, so 20% can seem silent. This makes the low part of the "
                    "slider stronger. 100% stays as loud as it is now, and nothing extra is installed."),
                  Fix(_("Make it stronger"), on, undo=off,
                      explain=_("Changes the volume slider for {}. It sounds as loud as now, but the slider shows a lower number. "
                                "The sound is gone for a few seconds.").format(c["title"])))


SOF = {"arch": "sof-firmware", "fedora": "alsa-sof-firmware", "debian": "firmware-sof-signed", "suse": "sof-firmware"}


def firmware():
    """Newer laptops (Intel) show no sound card at all until the SOF firmware is installed."""
    cards = read("/proc/asound/cards")
    if cards and "no soundcards" not in cards:
        return None
    _c, pci = sh(["lspci", "-nn"])
    if not re.search(r"(Audio device|Multimedia audio controller).*\[8086:", pci):
        return None
    pkg = SOF.get(distro())
    cmd = install_cmd([pkg]) if pkg else None
    return Result(FAIL, _("Your sound chip needs firmware"),
                  _("Newer laptops have no sound until this small driver file (SOF) is installed. "
                    "Restart the computer afterwards."),
                  Fix(_("Install"), cmd, root=True) if cmd else None)


recipe(Recipe("sound", "audio-volume-muted-symbolic", _("No sound"),
              _("Speakers, headset, microphone"),
              ["sound", "audio", "speaker", "headset", "mic", "microphone", "volume", "quiet", "low", "loudness",
               "ljud", "volym", "tyst", "svagt", "högtalare", "mikrofon", "discord", "bluetooth", "hdmi", "muffled", "pulseaudio", "firmware"],
              [services, pulse_conflict, firmware, low_volume, output, cards_off, bluetooth, mic], live=lambda: sh(["wpctl", "status"])[1].split("Video")[0]))
