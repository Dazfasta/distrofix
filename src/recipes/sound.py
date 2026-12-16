"""No sound / microphone problems (PipeWire + WirePlumber)."""
import re
from core import Recipe, Result, Fix, OK, WARN, FAIL, INFO, recipe, sh, have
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


def output():
    vol, muted = _vol("@DEFAULT_AUDIO_SINK@")
    name = _name("@DEFAULT_AUDIO_SINK@")
    if vol is None or not name or "dummy" in name.lower():
        return Result(FAIL, _("No speakers or headphones found"),
                      _("The computer can't see any sound output. Check the cable or USB, "
                        "then restart sound."), RESTART)
    res = [Result(INFO, _("Sound plays through: {}").format(name),
                  _("If this is the wrong device, pick another one in Settings → Sound."))]
    if muted:
        res.append(Result(FAIL, _("Your speakers are muted"), "",
                          Fix(_("Unmute"), ["wpctl", "set-mute", "@DEFAULT_AUDIO_SINK@", "0"])))
    elif vol < 0.05:
        res.append(Result(WARN, _("The volume is almost zero ({}%)").format(round(vol * 100)), "",
                          Fix(_("Set to 50%"), ["wpctl", "set-volume", "@DEFAULT_AUDIO_SINK@", "0.5"])))
    else:
        res.append(Result(OK, _("Volume is {}%").format(round(vol * 100))))
    return res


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
    return Result(OK, _("Microphone works: {} ({}%)").format(name, round(vol * 100)))


recipe(Recipe("sound", "audio-volume-muted-symbolic", _("No sound"),
              _("Speakers, headset, microphone"),
              ["sound", "audio", "speaker", "headset", "mic", "microphone", "volume",
               "ljud", "högtalare", "mikrofon", "discord"],
              [services, output, mic]))
