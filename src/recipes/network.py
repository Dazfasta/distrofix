"""Internet, Wi-Fi, Bluetooth and printers."""
import re, socket
from core import Recipe, Result, Fix, OK, WARN, FAIL, INFO, recipe, sh, have, read
from i18n import _


def _rfkill():
    """{'wlan': blocked?, 'bluetooth': blocked?} from /sys (no root needed)."""
    import glob
    out = {}
    for d in glob.glob("/sys/class/rfkill/rfkill*"):
        t = read(f"{d}/type")
        blocked = read(f"{d}/soft") == "1" or read(f"{d}/hard") == "1"
        out[t] = out.get(t, False) or blocked
    return out


def internet():
    if not have("nmcli"):
        return None
    _c, state = sh(["nmcli", "-t", "-f", "RUNNING", "general"])
    if state.strip() != "running":
        return Result(FAIL, _("The network service isn't running"), "",
                      Fix(_("Start it"), ["systemctl", "enable", "--now", "NetworkManager"], root=True))
    _c, conn = sh(["nmcli", "networking", "connectivity", "check"], timeout=15)
    conn = conn.strip()
    if conn == "full":
        try:
            socket.getaddrinfo("flathub.org", 443)
        except OSError:
            return Result(FAIL, _("Connected, but websites can't be found (DNS)"),
                          _("Restarting the network usually fixes it."),
                          Fix(_("Restart network"), ["systemctl", "restart", "NetworkManager"], root=True))
        return Result(OK, _("Internet works"))
    if conn == "portal":
        return Result(WARN, _("You need to log in to this network"),
                      _("Hotels, trains and cafés often show a login page first."),
                      Fix(_("Open login page"), ["xdg-open", "http://nmcheck.gnome.org"], confirm=False))
    return Result(FAIL, _("No internet"), _("Check the cable or pick a Wi-Fi network in the top bar."))


def wifi():
    rf = _rfkill()
    if "wlan" not in rf:
        return None   # no Wi-Fi card – desktop on cable
    if rf["wlan"]:
        return Result(FAIL, _("Wi-Fi is switched off (airplane mode or a key)"),
                      _("Some laptops have a Wi-Fi key or switch – it may also be blocked in software."),
                      Fix(_("Turn on"), ["rfkill", "unblock", "wlan"], root=True))
    _c, out = sh(["nmcli", "radio", "wifi"])
    if out.strip() == "disabled":
        return Result(FAIL, _("Wi-Fi is turned off"), "", Fix(_("Turn on"), ["nmcli", "radio", "wifi", "on"]))
    return Result(OK, _("Wi-Fi is on"))


def bluetooth():
    rf = _rfkill()
    if "bluetooth" not in rf:
        return None
    if rf["bluetooth"]:
        return Result(FAIL, _("Bluetooth is blocked (airplane mode)"), "",
                      Fix(_("Turn on"), ["rfkill", "unblock", "bluetooth"], root=True))
    if sh(["systemctl", "is-active", "bluetooth"])[1] != "active":
        return Result(FAIL, _("The Bluetooth service isn't running"), "",
                      Fix(_("Start it"), ["systemctl", "enable", "--now", "bluetooth"], root=True))
    _c, out = sh(["bluetoothctl", "show"])
    if "Powered: no" in out:
        return Result(FAIL, _("Bluetooth is turned off"), "",
                      Fix(_("Turn on"), ["bluetoothctl", "power", "on"]))
    n = len(re.findall(r"^Device ", sh(["bluetoothctl", "devices", "Connected"])[1], re.M))
    return Result(OK, _("Bluetooth is on ({} connected)").format(n))


def printers():
    if not have("lpstat"):
        return None
    if sh(["systemctl", "is-active", "cups"])[1] != "active" and \
       sh(["systemctl", "is-active", "cups.socket"])[1] != "active":
        return Result(WARN, _("The printing service isn't running"),
                      _("Needed if you want to print."),
                      Fix(_("Start it"), ["systemctl", "enable", "--now", "cups.socket"], root=True))
    _c, out = sh(["lpstat", "-p"])
    names = re.findall(r"^printer (\S+)", out, re.M)
    if not names:
        tool = (["gnome-control-center", "printers"] if have("gnome-control-center") else
                ["systemsettings", "kcm_printer_manager"] if have("systemsettings") else
                ["system-config-printer"] if have("system-config-printer") else None)
        return Result(INFO, _("No printer is set up"),
                      _("Most network printers are found automatically."),
                      Fix(_("Add printer"), tool, confirm=False) if tool else None)
    disabled = re.findall(r"^printer (\S+) disabled", out, re.M)
    if disabled:
        return Result(WARN, _("Printer is paused: {}").format(disabled[0]), "",
                      Fix(_("Resume"), ["cupsenable", disabled[0]]))
    return Result(OK, _("Printer ready: {}").format(", ".join(names)))


recipe(Recipe("network", "network-wireless-symbolic", _("Internet & Bluetooth"),
              _("Wi-Fi, Bluetooth, printer"),
              ["internet", "wifi", "wi-fi", "network", "bluetooth", "headphones", "printer", "print",
               "nätverk", "skrivare", "hörlurar"],
              [internet, wifi, bluetooth, printers]))
