"""Game controller not found / no vibration."""
import os, re
from core import Recipe, Result, Fix, OK, WARN, FAIL, recipe, sh, read
from i18n import _

# USB vendors that make gamepads (Microsoft, Sony, Nintendo, Logitech, 8BitDo, GameSir,
# PowerA, PDP, Hori, Razer, Nacon, Valve)
PAD_VENDORS = {"045e", "054c", "057e", "046d", "2dc8", "3537", "20d6", "0e6f", "0f0d",
               "1532", "146b", "28de"}


def _input_devices():
    """Parse /proc/bus/input/devices into a list of dicts."""
    devs, cur = [], {}
    for line in read("/proc/bus/input/devices").splitlines() + [""]:
        if not line.strip():
            if cur:
                devs.append(cur)
            cur = {}
            continue
        kind, _sep, rest = line.partition(": ")
        if kind == "I":
            cur["vendor"] = re.search(r"Vendor=(\w+)", rest).group(1).lower()
        elif kind == "N":
            cur["name"] = rest.split("=", 1)[1].strip('"')
        elif kind == "H":
            cur["handlers"] = rest.split("=", 1)[1].split()
        elif kind == "B" and rest.startswith("FF="):
            cur["ff"] = rest[3:].replace(" ", "").strip("0") != ""
    return devs


def _pads():
    return [d for d in _input_devices() if any(h.startswith("js") for h in d.get("handlers", []))]


def found():
    pads = _pads()
    if pads:
        return Result(OK, _("Controller found: {}").format(", ".join(p["name"] for p in pads)))
    # Nothing as a joystick – is a gamepad plugged in on USB at all?
    _c, usb = sh(["lsusb"])
    plugged = [l for l in usb.splitlines()
               if re.search(r"ID (\w{4}):", l) and re.search(r"ID (\w{4}):", l).group(1) in PAD_VENDORS]
    loaded = os.path.isdir("/sys/module/xpad")
    if plugged and not loaded:
        return Result(FAIL, _("A controller is plugged in, but its driver isn't loaded"),
                      plugged[0].split(" ", 6)[-1],
                      Fix(_("Load driver"), ["modprobe", "xpad"], root=True,
                          explain=_("Loads the Xbox-style controller driver (xpad).")))
    if plugged:
        return Result(FAIL, _("A controller is plugged in, but it doesn't show up as a gamepad"),
                      _("Many controllers have modes. Try the Xbox mode "
                        "(often: hold a button combo while plugging in, see the manual)."))
    return Result(FAIL, _("No controller found"),
                  _("Plug it in with a cable first. If it's wireless, check that the "
                    "dongle is in and the controller is on."))


def vibration():
    pads = _pads()
    if not pads:
        return None
    res = []
    for p in pads:
        if p.get("ff"):
            res.append(Result(OK, _("Vibration is supported: {}").format(p["name"])))
        else:
            detail = _("The driver doesn't support vibration for this model. "
                       "Switching the controller to Xbox mode often helps.")
            if "xbox" in p["name"].lower():
                detail = _("Xbox controllers over Bluetooth need the 'xpadneo' driver for vibration. "
                           "With a USB cable, vibration works without it.")
            res.append(Result(WARN, _("No vibration on {}").format(p["name"]), detail))
    return res


def access():
    """Can the user read the controller?  (Games need this.)"""
    pads = _pads()
    if not pads:
        return None
    for p in pads:
        ev = next((h for h in p["handlers"] if h.startswith("event")), None)
        if ev and not os.access(f"/dev/input/{ev}", os.R_OK):
            return Result(WARN, _("Games may not be allowed to read the controller"),
                          _("/dev/input/{} isn't readable for your user. Usually Steam's "
                            "udev rules fix this (package 'steam-devices' or 'game-devices-udev').")
                          .format(ev))
    return Result(OK, _("Games can read the controller"))


recipe(Recipe("controller", "input-gaming-symbolic", _("Controller"),
              _("Not found / no vibration"),
              ["controller", "gamepad", "joystick", "xbox", "playstation", "vibration", "rumble",
               "handkontroll", "kontroll", "vibration"],
              [found, vibration, access]))
