"""Collect the source files of a folder, with common secrets masked."""
import argparse
import json
import re
from pathlib import Path

TEXT_EXT = {
    ".c", ".h", ".cpp", ".hpp", ".cc", ".ino", ".s", ".ld", ".py", ".js", ".jsx", ".ts", ".tsx",
    ".java", ".kt", ".go", ".rs", ".cs", ".php", ".rb", ".swift", ".sql", ".sh", ".cmake",
    ".md", ".txt", ".yml", ".yaml", ".toml", ".ini", ".cfg", ".json", ".html", ".css",
}
TEXT_NAMES = {"Makefile", "CMakeLists.txt", "Dockerfile"}
SKIP_DIRS = {".git", "node_modules", "build", "dist", "out", "Debug", "Release", "__pycache__",
             ".venv", "venv", "target", "managed_components", ".idea", ".vscode"}
SKIP_NAMES = re.compile(r"(^\.env)|(\.(pem|key|p12|pfx|keystore|jks)$)|(secret|credential)", re.I)
MAX_BYTES = 200_000

WORD = r"(?:pass(?:word|wd)?|psk|ssid|secret|token|api[_-]?key|private[_-]?key|auth[_-]?key|client[_-]?secret)"
RULES = [
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----", re.S), "***"),
    (re.compile(r"(?i)(%s[\w\]\[]*[\"']?\s*(?:=|:|,)\s*)([\"'])(?:(?!\2).)+\2" % WORD), r"\1\2***\2"),
    (re.compile(r"(?im)^(\s*#\s*define\s+\w*%s\w*\s+)\S.*$" % WORD), r"\1***"),
    (re.compile(r"(?im)^(\s*(?:export\s+)?\w*%s\w*\s*[=:]\s*)[^\s\"'(){};,]{4,}\s*$" % WORD), r"\1***"),
    (re.compile(r"(\w+://[^/\s:@\"']+:)[^@\s\"']+@"), r"\1***@"),
    (re.compile(r"\b(ghp_[A-Za-z0-9]{20,}|github_pat_\w{20,}|AKIA[0-9A-Z]{16}|sk-[A-Za-z0-9_-]{20,}|xox[bap]-[A-Za-z0-9-]{10,})"), "***"),
]


def mask(text):
    for pattern, repl in RULES:
        text = pattern.sub(repl, text)
    return text


def read_text(path):
    data = path.read_bytes()
    if b"\0" in data[:4000]:
        return None
    for enc in ("utf-8-sig", "cp949"):
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            pass
    return data.decode("utf-8", "replace")


def scan(root):
    root = Path(root).resolve()
    files = {}
    skipped = []
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if path.is_symlink() or not path.is_file() or any(p in SKIP_DIRS for p in rel.parts[:-1]):
            continue
        name = rel.as_posix()
        if SKIP_NAMES.search(path.name):
            skipped.append(name + " (may hold secrets)")
        elif path.suffix.lower() not in TEXT_EXT and path.name not in TEXT_NAMES:
            continue
        elif path.stat().st_size > MAX_BYTES:
            skipped.append(name + " (too large)")
        else:
            text = read_text(path)
            if text is not None:
                files[name] = mask(text.replace("\r\n", "\n"))
    return files, skipped


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("-o", "--output", default="scan.json")
    args = ap.parse_args()
    files, skipped = scan(args.folder)
    Path(args.output).write_text(json.dumps({"files": files, "skipped": skipped}, ensure_ascii=False), encoding="utf-8")
    for name, text in files.items():
        print("%6d  %s" % (text.count("\n") + 1, name))
    for item in skipped:
        print("skipped", item)
    print("%d files" % len(files))
