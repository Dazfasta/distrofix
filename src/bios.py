"""BIOS updates straight from the board maker (ASUS for now) – no website needed.

fetch_latest()  -> dict with version, date, notes, url, sha256 (or None)
download(info, on_progress) -> path to the extracted BIOS file
usb_sticks()    -> USB partitions the file can go on
copy_to_usb(path, part) / format_fat32(part)"""
import hashlib, json, os, re, shutil, time, urllib.parse, urllib.request, zipfile
from core import read, sh

CACHE = os.path.expanduser("~/.cache/distrofix")
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64)"}


def board():
    return {"vendor": read("/sys/class/dmi/id/board_vendor"), "name": read("/sys/class/dmi/id/board_name"),
            "version": read("/sys/class/dmi/id/bios_version"), "date": read("/sys/class/dmi/id/bios_date")}


def supported():
    return "ASUS" in board()["vendor"].upper()


def _clean(html):
    txt = re.sub(r"<br\s*/?>", "\n", html or "")
    return re.sub(r"<[^>]+>", "", txt).strip().strip('"').strip()


def fetch_latest():
    b = board()
    if not supported() or not b["name"]:
        return None
    cache = os.path.join(CACHE, "bios-latest.json")
    try:
        if time.time() - os.path.getmtime(cache) < 86400:
            return json.load(open(cache))
    except (OSError, ValueError):
        pass
    url = ("https://www.asus.com/support/api/product.asmx/GetPDBIOS?website=global&cpu=&model="
           + urllib.parse.quote(b["name"]))
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=15) as r:
            data = json.loads(r.read())
    except (OSError, ValueError):
        return None
    for grp in data.get("Result", {}).get("Obj", []):
        if grp.get("Name") == "BIOS" and grp.get("Files"):
            f = grp["Files"][0]
            info = {"version": f.get("Version", ""), "date": (f.get("ReleaseDate") or "").replace("/", "-"),
                    "notes": _clean(f.get("Description")), "size": f.get("FileSize", ""),
                    "url": (f.get("DownloadUrl") or {}).get("Global", ""), "sha256": (f.get("sha256") or "").lower()}
            os.makedirs(CACHE, exist_ok=True)
            json.dump(info, open(cache, "w"))
            return info
    return None


def newer(info):
    try:
        return int(info["version"]) > int(board()["version"])
    except (ValueError, TypeError, KeyError):
        return False


def download(info, on_progress):
    """Download + verify + unzip.  Returns the .CAP/.ROM path.  Raises on error."""
    folder = os.path.join(CACHE, "bios")
    os.makedirs(folder, exist_ok=True)
    zpath = os.path.join(folder, os.path.basename(urllib.parse.urlparse(info["url"]).path))
    req = urllib.request.Request(info["url"].replace(" ", "%20"), headers=UA)
    h = hashlib.sha256()
    with urllib.request.urlopen(req, timeout=30) as r, open(zpath + ".part", "wb") as out:
        total, done = int(r.headers.get("Content-Length") or 0), 0
        while chunk := r.read(1 << 16):
            out.write(chunk)
            h.update(chunk)
            done += len(chunk)
            on_progress(done / total if total else None, f"{done >> 20} / {total >> 20} MB")
    if info.get("sha256") and h.hexdigest() != info["sha256"]:
        os.remove(zpath + ".part")
        raise ValueError("checksum mismatch – the download is damaged, try again")
    os.replace(zpath + ".part", zpath)
    with zipfile.ZipFile(zpath) as z:
        caps = [n for n in z.namelist() if n.upper().endswith((".CAP", ".ROM", ".BIN"))]
        if not caps:
            raise ValueError("no BIOS file inside the download")
        z.extract(caps[0], folder)
    return os.path.join(folder, caps[0])


def usb_sticks():
    code, out = sh(["lsblk", "-J", "-b", "-o", "PATH,TYPE,TRAN,RM,FSTYPE,LABEL,SIZE,MOUNTPOINT,MODEL"])
    if code:
        return []
    found = []
    for disk in json.loads(out).get("blockdevices", []):
        if disk.get("tran") != "usb":
            continue
        for p in disk.get("children") or []:
            if p.get("type") == "part":
                found.append({"path": p["path"], "fs": p.get("fstype") or "", "label": p.get("label") or "",
                              "size": int(p.get("size") or 0), "mount": p.get("mountpoint"),
                              "model": (disk.get("model") or "USB").strip()})
    return found


def copy_to_usb(path, part):
    mount = part["mount"]
    if not mount:
        code, out = sh(["udisksctl", "mount", "-b", part["path"]], timeout=30)
        m = re.search(r" at (.+?)\.?$", out.strip())
        if code or not m:
            raise OSError(out or "could not open the USB stick")
        mount = m.group(1)
    shutil.copy(path, os.path.join(mount, os.path.basename(path)))
    sh(["sync"], timeout=120)
    return mount


def format_fat32(part):
    """Erases the partition and makes it FAT32 (needs admin)."""
    sh(["udisksctl", "unmount", "-b", part["path"]], timeout=30)
    code, out = sh(["pkexec", "mkfs.vfat", "-F", "32", "-n", "BIOS", part["path"]], timeout=120)
    if code:
        raise OSError(out or "formatting failed")
