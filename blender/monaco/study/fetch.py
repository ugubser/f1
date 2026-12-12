"""Fetch only the pinned CC0 sources for the optional Blender study."""

from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import sys
from urllib.request import Request, urlopen


def digest(p):
    with p.open("rb") as stream:
        h = hashlib.sha256()
        for chunk in iter(lambda: stream.read(262144), b""):
            h.update(chunk)
        return h.hexdigest()


def fetch(item):
    name, (url, sha) = item
    path = (work / name).resolve()
    if not path.is_relative_to(work) or not url.startswith(
        (
            "https://dl.polyhaven.org/file/ph-assets/Models/",
            "https://dl.polyhaven.org/file/ph-assets/Textures/",
            "https://mint.gg/free-3d-models/download/",
        )
    ):
        raise ValueError(name)
    path.parent.mkdir(exist_ok=True, parents=True)
    if not path.exists():
        tmp = path.with_suffix(path.suffix + ".part")
        try:
            request = Request(url, headers={"User-Agent": "F1MonacoScene/1.0"})
            with urlopen(request, timeout=60) as response, tmp.open("wb") as stream:
                for chunk in iter(lambda: response.read(262144), b""):
                    stream.write(chunk)
            if digest(tmp) != sha:
                raise ValueError(f"Updated source requires review: {name}")
            tmp.replace(path)
        finally:
            tmp.unlink(missing_ok=True)
    if digest(path) != sha:
        raise ValueError(f"Unexpected local content: {name}")


if __name__ == "__main__":
    work = Path(sys.argv[1]).resolve()
    sources = json.loads(Path(__file__).with_name("sources.json").read_text())
    with ThreadPoolExecutor(4) as executor:
        list(executor.map(fetch, sources.items()))
    print(f"Checked {len(sources)} source files")
