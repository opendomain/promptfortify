"""Bounded static inspection of UTF-8 files, folders and ZIP archives; never extracts or executes."""
import argparse
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import zipfile
from scan_prompt import scan, summarize, render, MAX_BYTES, RANK

MAX_FILES = 256
MAX_TOTAL = 16_000_000
MAX_ARCHIVE = 20_000_000
MAX_RATIO = 200
EXCLUDED_FOLDERS = {".git", "node_modules", "__pycache__"}
# Media is excluded only when its signature matches its extension; anything else that is not text stays "incomplete".
MEDIA = {".png": b"\x89PNG\r\n\x1a\n", ".jpg": b"\xff\xd8\xff", ".jpeg": b"\xff\xd8\xff", ".gif": b"GIF8", ".ico": b"\0\0\1\0",
         ".woff": b"wOFF", ".woff2": b"wOF2", ".ttf": b"\0\1\0\0", ".otf": b"OTTO", ".mp3": b"ID3"}

def is_media(name, head):
    suffix = PurePosixPath(str(name).replace(chr(92), "/")).suffix.lower()
    if suffix == ".webp":
        return head[:4] == b"RIFF" and head[8:12] == b"WEBP"
    if suffix == ".mp4":
        return head[4:8] == b"ftyp"
    return suffix in MEDIA and head.startswith(MEDIA[suffix])

def scan_bundle(inputs):
    files, skipped, excluded = [], [], []
    total = 0
    attempted = 0
    limited = False
    def skip(name, reason):
        nonlocal limited
        limited = True
        if len(skipped) < MAX_FILES:
            skipped.append({"path": str(name), "reason": reason})
    def exclude(name, reason):
        # Left out by design: always reported, but does not make the scan incomplete.
        excluded.append({"path": str(name), "reason": reason})
    def reserve(name, size):
        nonlocal attempted
        if attempted >= MAX_FILES:
            skip(name, "file count limit")
            return False
        attempted += 1
        if size > MAX_BYTES or total + size > MAX_TOTAL:
            skip(name, "byte budget exceeded")
            return False
        return True
    def inspect(name, raw):
        nonlocal total
        total += len(raw)
        try:
            result = scan(raw, name)
            files.append({"path": str(name), **result})
            if result["findings_truncated"] or any(f["category"] in {"decode-limit", "python-ast-incomplete"} for f in result["findings"]):
                skip(name, "static inspection incomplete")
        except (ValueError, UnicodeError, RuntimeError, MemoryError):
            skip(name, "non-UTF-8 or unscannable content")
    def archive(path):
        try:
            if path.stat().st_size > MAX_ARCHIVE:
                skip(path, "archive size limit")
                return
            with zipfile.ZipFile(path) as z:
                entries = z.infolist()
                if len(entries) > MAX_FILES:
                    skip(path, "archive member count limit")
                seen = set()
                for i in entries[:MAX_FILES]:
                    name = i.filename
                    label = f"{path}!/{name}"
                    normalized = name.replace(chr(92), "/")
                    parts = PurePosixPath(normalized).parts
                    mode = (i.external_attr >> 16) & 0xffff
                    if (not parts or normalized.startswith("/") or ".." in parts or ":" in normalized or chr(92) in name
                            or stat.S_ISLNK(mode) or normalized.casefold() in seen):
                        skip(label, "unsafe or duplicate archive member path")
                        continue
                    seen.add(normalized.casefold())
                    if i.is_dir():
                        continue
                    if i.flag_bits & 1 or (i.file_size and i.file_size / max(i.compress_size, 1) > MAX_RATIO):
                        skip(label, "encrypted or high-ratio archive member")
                        continue
                    if name.lower().endswith((".zip", ".7z", ".tar", ".gz", ".rar")):
                        skip(label, "nested archives unsupported")
                        continue
                    try:
                        with z.open(i) as stream:
                            head = stream.read(16)
                    except (OSError, RuntimeError, ValueError, NotImplementedError, zipfile.BadZipFile):
                        head = b""
                    if is_media(name, head):
                        exclude(label, "media file, not text")
                        continue
                    if not reserve(label, i.file_size):
                        continue
                    try:
                        with z.open(i) as stream:
                            raw = stream.read(MAX_BYTES + 1)
                        if len(raw) != i.file_size or len(raw) > MAX_BYTES:
                            skip(label, "unexpected member size")
                        else:
                            inspect(label, raw)
                    except (OSError, RuntimeError, ValueError, NotImplementedError, zipfile.BadZipFile):
                        skip(label, "archive member unreadable")
        except (OSError, ValueError, RuntimeError, zipfile.BadZipFile):
            skip(path, "archive unavailable or invalid")
    def file(path):
        try:
            if path.is_symlink() or not path.is_file():
                skip(path, "not a regular file or symlink")
                return
            if path.suffix.lower() == ".zip":
                if reserve(path, 0):
                    archive(path)
                return
            if path.suffix.lower() in {".7z", ".tar", ".gz", ".rar"}:
                skip(path, "unsupported archive type")
                return
            size = path.stat().st_size
            with path.open("rb") as stream:
                head = stream.read(16)
            if is_media(path, head):
                exclude(path, "media file, not text")
                return
            if not reserve(path, size):
                return
            with path.open("rb") as stream:
                raw = stream.read(MAX_BYTES + 1)
            if len(raw) != size or len(raw) > MAX_BYTES:
                skip(path, "file changed or exceeded size")
                return
            inspect(path, raw)
        except OSError:
            skip(path, "unreadable file")
    for given in inputs:
        path = Path(given)
        if path.is_dir() and not path.is_symlink():
            def error(_):
                skip(path, "unreadable folder")
            for root, dirs, names in os.walk(path, followlinks=False, onerror=error):
                dirs.sort(); names.sort()
                for d in list(dirs):
                    if (Path(root)/d).is_symlink():
                        skip(Path(root)/d, "symlink")
                        dirs.remove(d)
                    elif d in EXCLUDED_FOLDERS:
                        exclude(Path(root)/d, "generated or metadata folder")
                        dirs.remove(d)
                for name in names:
                    if attempted >= MAX_FILES:
                        skip(path, "file count limit")
                        break
                    file(Path(root)/name)
                if attempted >= MAX_FILES:
                    break
        else:
            file(path)
    return {"scanner":"promptfortify-bundle-v2", "files_scanned":len(files), "bytes_scanned":total,
            "findings_total":sum(f["findings_total"] for f in files), "incomplete":limited,
            "skipped":skipped, "excluded":excluded, "files":files, "limitation":"Static UTF-8 inspection only; no extraction or execution."}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("paths", nargs="+")
    p.add_argument("--fail-on", choices=["low","medium","high"])
    p.add_argument("--strict", action="store_true", help="Also exit 2 when media files or .git, node_modules and __pycache__ folders were left out")
    p.add_argument("--full", action="store_true", help="Print every finding for every file instead of a short summary; can be very long")
    args = p.parse_args()
    report = scan_bundle(args.paths)
    print(render(report if args.full else summarize(report, [(f["path"], f["findings"]) for f in report["files"]], ("skipped", "excluded"))))
    if report["incomplete"] or (args.strict and report["excluded"]):
        return 2
    return int(bool(args.fail_on and any(RANK[f["severity"]] >= RANK[args.fail_on] for file in report["files"] for f in file["findings"])))
if __name__ == "__main__":
    sys.exit(main())
