"""Bounded static inspection of UTF-8 files, folders and ZIP archives; never extracts or executes."""
import argparse
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import zipfile
from scan_prompt import scan, MAX_BYTES

MAX_FILES = 256
MAX_TOTAL = 16_000_000
MAX_ARCHIVE = 20_000_000
MAX_RATIO = 200

def scan_bundle(inputs):
    files, skipped = [], []
    total = 0
    attempted = 0
    limited = False
    def skip(name, reason):
        nonlocal limited
        limited = True
        if len(skipped) < MAX_FILES:
            skipped.append({"path": str(name), "reason": reason})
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
                    if (Path(root)/d).is_symlink() or d in {".git", "node_modules", "__pycache__"}:
                        skip(Path(root)/d, "symlink or excluded generated/metadata folder")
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
            "skipped":skipped, "files":files, "limitation":"Static UTF-8 inspection only; no extraction or execution."}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("paths", nargs="+")
    p.add_argument("--fail-on", choices=["low","medium","high"])
    args = p.parse_args()
    report = scan_bundle(args.paths)
    print(json.dumps(report, indent=2, ensure_ascii=True))
    if report["incomplete"]:
        return 2
    ranks = {"low":1,"medium":2,"high":3}
    return int(bool(args.fail_on and any(ranks[f["severity"]] >= ranks[args.fail_on] for file in report["files"] for f in file["findings"])))
if __name__ == "__main__":
    sys.exit(main())
