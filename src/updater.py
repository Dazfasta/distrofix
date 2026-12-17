"""Updates from GitHub. Distrofix is installed in the user's home folder, so no password is needed."""
import json, os, shutil, subprocess, tarfile, tempfile, time, urllib.request

REPO = "Dazfasta/distrofix"
CACHE = os.path.expanduser("~/.cache/distrofix/update.json")
DEST = os.path.expanduser("~/.local/share/distrofix")
BIN = os.path.expanduser("~/.local/bin/distrofix")
HERE = os.path.dirname(os.path.abspath(__file__))


def _ver(v):
    try:
        return tuple(int(x) for x in v.strip().lstrip("v").split(".")[:3])
    except ValueError:
        return (0,)


def newer_version(current, force=False):
    """-> the newest version on GitHub if newer than current, else None.
    Asks GitHub at most every 3 hours (cached) unless force – costs nothing on a slow computer."""
    try:
        with open(CACHE) as f:
            c = json.load(f)
    except (OSError, ValueError):
        c = {}
    if force or time.time() - c.get("at", 0) > 3 * 3600:
        try:
            req = urllib.request.Request(f"https://api.github.com/repos/{REPO}/releases/latest",
                                         headers={"User-Agent": "Distrofix", "Accept": "application/vnd.github+json"})
            with urllib.request.urlopen(req, timeout=6) as r:
                c = {"at": time.time(), "latest": json.load(r).get("tag_name", "").lstrip("v")}
        except Exception:
            c = {"at": time.time() - 2 * 3600, "latest": c.get("latest")}  # offline: try again in an hour
        try:
            os.makedirs(os.path.dirname(CACHE), exist_ok=True)
            with open(CACHE, "w") as f:
                json.dump(c, f)
        except OSError:
            pass
    latest = c.get("latest") or ""
    return latest if latest and _ver(latest) > _ver(current) else None


def self_installed():
    """True when this copy came from install.sh (~/.local/share/distrofix) and can replace itself."""
    return os.path.realpath(HERE).startswith(os.path.realpath(DEST) + os.sep)


def update(ver, progress):
    """Downloads version ver and installs it with its own install.sh. progress(fraction or None, step).
    -> True on success."""
    tmp = tempfile.mkdtemp(prefix="distrofix-update-")
    try:
        url = f"https://github.com/{REPO}/archive/refs/tags/v{ver}.tar.gz"
        tgz = os.path.join(tmp, "src.tar.gz")
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Distrofix"}),
                                    timeout=30) as r, open(tgz, "wb") as f:
            total, got = int(r.headers.get("Content-Length") or 0), 0
            while chunk := r.read(65536):
                f.write(chunk)
                got += len(chunk)
                progress(got / total if total else None, "download")
        with tarfile.open(tgz) as t:
            try:
                t.extractall(tmp, filter="data")
            except TypeError:  # Python without extraction filters
                t.extractall(tmp)
        src = next(os.path.join(tmp, n) for n in os.listdir(tmp) if os.path.isdir(os.path.join(tmp, n)))
        progress(None, "install")
        return subprocess.run(["sh", os.path.join(src, "install.sh")], stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL, timeout=300).returncode == 0
    except Exception:
        return False
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def restart():
    """Starts the new version a moment after this one has closed."""
    subprocess.Popen(["sh", "-c", f'sleep 1; exec "{BIN}"'], start_new_session=True)
