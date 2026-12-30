"""The studio's own constructors and routes, fetched from `GET /api/kit.py`: `from studio_kit import kit`."""
import importlib.util, os, re, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import drive

KEPT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "out", "kit")


def _load():
    request = urllib.request.Request(drive.endpoint() + "/kit.py", headers=drive.signed({}))
    with urllib.request.urlopen(request, timeout=120) as answer:
        source = answer.read()
        hashed = re.sub(r"[^0-9a-f]", "", (answer.headers.get("ETag") or "").lower()) or "unhashed"
    os.makedirs(KEPT, exist_ok=True)
    path = os.path.join(KEPT, f"{hashed}.py")
    written = f"{path}.{os.getpid()}"
    with open(written, "wb") as handle:
        handle.write(source)
    os.replace(written, path)
    spec = importlib.util.spec_from_file_location("kit", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


kit = _load()
