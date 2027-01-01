"""Download selected JLU South Pulse release assets and check every file.

Python 3.10+, standard library only. No GitHub login or Blender is needed.
"""
import argparse
import hashlib
from http.client import IncompleteRead
import json
from pathlib import Path, PurePosixPath
import re
import sys
import time
from urllib.error import URLError
from urllib.request import Request, urlopen
from zipfile import ZipFile, BadZipFile

INDEX = Path(__file__).resolve().parents[1] / "checksums"
BASE_URL = "https://github.com/aajonaa/JLU-South-Pulse/releases/download/"
GROUPS = {
    "scenes": {"scenes"},
    "build": {"build"},
    "opening": {"edit", "layers", "early"},
    "full": {"scenes", "edit", "layers", "early", "late"},
    "all": {"scenes", "edit", "layers", "early", "late", "build"},
}
BLOCK = 1024 * 1024


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(BLOCK), b""):
            h.update(chunk)
    return h.hexdigest()


def path_under(root, name):
    """Only extract named regular files inside root. Never follow local symlinks."""
    parts = PurePosixPath(name).parts
    if (not parts or any(c in name for c in "\\:\0") or name.startswith("/")
            or any(x in {"..", "."} for x in parts) or "/".join(parts) != name):
        raise ValueError(f"Unsafe path: {name!r}")
    path = root
    for part in parts:
        path = path / part
        if path.is_symlink():
            raise ValueError(f"Refusing to follow a symlink: {path}")
    if not path.resolve().is_relative_to(root):
        raise ValueError(f"Target outside output directory: {path}")
    return path


def manifest(mode):
    data = json.loads((INDEX / "archives.json").read_text(encoding="utf-8"))
    if not re.fullmatch(r"v\d+\.\d+\.\d+", data["version"]):
        raise ValueError("Invalid release tag")
    files = {}
    seen = set()
    for row in (INDEX / "files.sha256").read_text(encoding="utf-8").splitlines():
        if row.startswith("# "):
            key = row[2:]
            if key in files:
                raise ValueError(f"Duplicate archive: {key}")
            files[key] = {}
        elif row:
            checksum, name = row.split("  ", 1)
            if not re.fullmatch("[a-f0-9]{64}", checksum) or name in seen:
                raise ValueError(f"Invalid file entry: {name}")
            files[key][name] = checksum
            seen.add(name)

    result = []
    for item in data["archives"]:
        name = item["name"]
        if item["group"] not in GROUPS[mode]:
            continue
        if not re.fullmatch(r"JLU-[a-zA-Z0-9-]+\.zip", name):
            raise ValueError(f"Invalid archive: {name}")
        records = files[name]
        content = hashlib.sha256()
        for path, checksum in records.items():
            content.update(path.encode("utf-8") + b"\0" + bytes.fromhex(checksum))
        if content.hexdigest() != item["contents"] or len(records) != item["files"]:
            raise ValueError(f"File index does not match {name}")
        selected = records
        if mode == "opening":
            selected = {p: h for p, h in records.items() if for_opening(p)}
        result.append((item, selected))
    if not result:
        raise ValueError("Empty download selection")
    return data["version"], result


def for_opening(path):
    if path in ("Blender/00-South-Pulse.blend", "Blender/05-Sound-Edit.blend",
                "Blender/Media/Soundtrack.wav"):
        return False
    if path.startswith("Blender/Media/Stems/"):
        return False
    match = re.fullmatch(r"Blender/Media/Graphics/f(\d{4})\.png", path)
    return not match or int(match[1]) <= 400


def missing_files(root, records):
    missing = {}
    for name, digest in records.items():
        out = path_under(root, name)
        if not out.exists():
            missing[name] = digest
        elif not out.is_file() or sha256(out) != digest:
            raise FileExistsError(f"Local file differs. Preserving it: {out}\n"
                                  "Choose a clean folder with --output or move the edited file.")
    return missing


def download(url, archive, item):
    """Keep a partial download after network errors. Restart if ranges are ignored."""
    part = archive.with_suffix(".zip.part")
    if part.is_symlink() or (part.exists() and not part.is_file()):
        raise ValueError(f"Invalid partial file: {part}")
    for attempt in range(5):
        have = part.stat().st_size if part.exists() else 0
        if have > item["size"]:
            raise ValueError(f"Oversized partial file: {part}")
        try:
            if have < item["size"]:
                headers = {"User-Agent": "JLU-South-Pulse/1.0", "Accept-Encoding": "identity"}
                if have:
                    headers["Range"] = f"bytes={have}-"
                    print(f"  Resuming at {have / 1e6:.1f} MB", flush=True)
                with urlopen(Request(url, headers=headers), timeout=120) as req:
                    if req.status == 206:
                        if not req.headers.get("Content-Range", "").startswith(f"bytes {have}-"):
                            raise ValueError("Invalid range returned by the server")
                        mode = "ab"
                    elif req.status == 200:
                        mode = "wb"
                    else:
                        raise OSError(f"Unexpected HTTP status {req.status}")
                    with part.open(mode) as dst:
                        for chunk in iter(lambda: req.read(BLOCK), b""):
                            if dst.tell() + len(chunk) > item["size"]:
                                raise ValueError("Download exceeds published size")
                            dst.write(chunk)
            if part.stat().st_size != item["size"]:
                raise OSError("Download was cut short")
            if sha256(part) != item["sha256"]:
                raise ValueError(f"Checksum mismatch. Move the partial file and retry: {part}")
            if archive.exists():
                raise FileExistsError(f"Cache file appeared during download: {archive}")
            part.rename(archive)
            return
        except (URLError, TimeoutError, IncompleteRead, OSError) as exc:
            if attempt == 4 or isinstance(exc, (FileExistsError, PermissionError)):
                raise
            print(f"  {exc}. Retrying…", flush=True)
            time.sleep(2 ** (attempt + 1))


def unpack(archive, root, missing):
    with ZipFile(archive) as z:
        available = z.namelist()
        if len(set(available)) != len(available) or not missing.keys() <= set(available):
            raise ValueError(f"Missing or duplicate paths in {archive.name}")
        for name, digest in missing.items():
            dest = path_under(root, name)
            dest.parent.mkdir(parents=True, exist_ok=True)
            with z.open(name) as src:
                target = dest.open("xb")
                try:
                    with target:
                        h = hashlib.sha256()
                        for chunk in iter(lambda: src.read(BLOCK), b""):
                            target.write(chunk)
                            h.update(chunk)
                    if h.hexdigest() != digest:
                        raise ValueError(f"Unexpected data in {name}")
                except BaseException:
                    dest.unlink(missing_ok=True)
                    raise


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=GROUPS, nargs="?", default="scenes")
    p.add_argument("--output", type=Path, default=Path.cwd(), help="Extraction root")
    p.add_argument("--cache", type=Path, help="Folder for .zip and .zip.part files")
    p.add_argument("--keep", action="store_true", help="Keep archives downloaded by this run")
    p.add_argument("--offline", action="store_true", help="Use files in --cache only")
    opt = p.add_mutually_exclusive_group()
    opt.add_argument("--list", action="store_true", help="Show packages without downloading")
    opt.add_argument("--check", action="store_true", help="Check extracted files without a download")
    args = p.parse_args()
    root = args.output.expanduser().resolve()
    version, items = manifest(args.mode)
    cache = (args.cache or root / ".jlu-downloads" / version).expanduser().resolve()
    total = sum(x["size"] for x, _ in items)
    count = sum(len(files) for _, files in items)
    print(f"{version} | {args.mode} | {len(items)} archives | {count} files | "
          f"{total/1e9:.2f} GB to download from scratch", flush=True)
    for i, (item, files) in enumerate(items, start=1):
        name = item["name"]
        print(f"[{i}/{len(items)}] {name}  {item['size']/1e6:.1f} MB", flush=True)
        if args.list:
            continue
        missing = missing_files(root, files)
        if not missing:
            print("  Already verified")
            continue
        if args.check:
            raise FileNotFoundError(f"{len(missing)} missing, starting with {next(iter(missing))}")
        archive = path_under(cache, name)
        existing = archive.exists()
        if existing:
            if archive.stat().st_size != item["size"] or sha256(archive) != item["sha256"]:
                raise ValueError(f"Existing ZIP failed verification: {archive}")
        elif args.offline:
            raise FileNotFoundError(f"Provide this archive for offline use: {archive}")
        else:
            cache.mkdir(exist_ok=True, parents=True)
            download(f"{BASE_URL}{version}/{name}", archive, item)
        unpack(archive, root, missing)
        if not args.keep and not existing:
            archive.unlink()
        print(f"  Verified {len(files)} files", flush=True)
    if not args.list:
        print(f"OK — {count} verified files in {root}")


if __name__ == "__main__":
    try:
        main()
    except (KeyError, ValueError, OSError, BadZipFile) as exc:
        sys.exit(f"Error: {exc}")
