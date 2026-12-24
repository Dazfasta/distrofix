"""Game controller not found / no vibration."""
import glob, os, re
from core import Recipe, Result, Fix, OK, WARN, FAIL, recipe, read
from i18n import _

USB = "/sys/bus/usb/devices"
# The company alone says nothing: Logitech, Razer, Sony and Microsoft make mice, keyboards and speakers too.
# So a controller is known by what it tells Linux it is, and only then by its name.
XBOX = {("ff", "5d"), ("ff", "47"), ("ff", "d0"), ("58", "42")}          # interfaces that need the xpad driver
NAME = re.compile(r"controller|gamepad|game ?pad|joystick|dual ?shock|dual ?sense|\bpad\b", re.I)
NOT_PAD = re.compile(r"\bA?RGB\b|\bLEDs?\b|\bfans?\b|light|audio|speaker|headset|keyboard|mouse|keypad|touch ?pad|mouse ?pad|host|hub|storage|usb controller", re.I)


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


def _plugged():
    """Controllers on USB that Linux doesn't show as a gamepad: (name, does it miss its driver?)"""
    out = []
    for d in sorted(glob.glob(USB + "/*")):
        name = read(d + "/product")
        if not os.path.exists(d + "/idVendor") or read(d + "/bDeviceClass") == "09":
            continue
        xbox = pad = False
        for i in glob.glob(d + "/*:*"):
            if (read(i + "/bInterfaceClass").lower(), read(i + "/bInterfaceSubClass").lower()) in XBOX:
                driver = os.path.exists(i + "/driver")
                if driver and read(i + "/bInterfaceProtocol") == "81":
                    continue                         # a wireless receiver, waiting for its controller
                pad, xbox = True, xbox or not driver
            for r in glob.glob(i + "/*/report_descriptor"):
                try:
                    with open(r, "rb") as f:         # it begins with what it is: generic desktop, joystick or gamepad
                        pad = pad or f.read(4) in (b"\x05\x01\x09\x04", b"\x05\x01\x09\x05")
                except OSError:
                    pass
        if pad or NAME.search(name) and not NOT_PAD.search(name):
            out.append((name or read(d + "/idVendor") + ":" + read(d + "/idProduct"), xbox))
    return out


def found():
    pads = _pads()
    if pads:
        return Result(OK, _("Controller found: {}").format(", ".join(p["name"] for p in pads)))
    # Nothing as a joystick – is a gamepad plugged in on USB at all?
    plugged = _plugged()
    lost = [n for n, driver_missing in plugged if driver_missing]
    if lost:
        return Result(FAIL, _("A controller is plugged in, but its driver isn't loaded"), lost[0],
                      Fix(_("Load driver"), ["modprobe", "xpad"], root=True,
                          explain=_("Loads the Xbox-style controller driver (xpad).")))
    if plugged:
        return Result(FAIL, _("A controller is plugged in, but it doesn't show up as a gamepad"),
                      _("Many controllers have modes. Try the Xbox mode "
                        "(often: hold a button combo while plugging in, see the manual)."))
    r = Result(FAIL, _("No controller found"),
               _("Plug it in with a cable first. If it's wireless, check that the "
                 "dongle is in and the controller is on."))
    r.asked = True                                   # not everybody has one: only a problem for the person who opened this card
    return r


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
