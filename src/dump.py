from pathlib import Path

ROOT = Path(".")
EXTS = {".py", ".json"}
SKIP_DIRS = {"__pycache__", ".git", "venv", ".venv"}

out = []
for p in sorted(ROOT.rglob("*")):
    if p.is_file() and p.suffix.lower() in EXTS and p.name != "dump.py":
        if not any(d in SKIP_DIRS for d in p.parts):
            out.append(f"\n===== FILE: {p.as_posix()} =====\n")
            out.append(p.read_text(encoding="utf-8", errors="replace"))

Path("project_dump.txt").write_text("".join(out), encoding="utf-8")
print(f"OK : {len(out) // 2} fichiers exportés dans project_dump.txt")