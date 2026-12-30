#!/usr/bin/env python3
"""Builds the site into _site/ from files/, posts/ and profile.json.
Needs only Python 3, git and poppler-utils (pdfinfo, pdftoppm)."""
import datetime, hashlib, html, json, re, shutil, subprocess, unicodedata
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "_site"
KINDS = {".pdf": "pdf", ".png": "image", ".jpg": "image", ".jpeg": "image", ".gif": "image",
         ".webp": "image", ".svg": "image", ".mp4": "video", ".webm": "video", ".md": "md",
         ".tex": "text", ".py": "text", ".txt": "text", ".csv": "text", ".json": "text", ".bib": "text"}
DATED = re.compile(r"^(\d{4}-\d{2}-\d{2})[ _-]+(.+)$")


def run(*cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT, errors="replace")
    return r.stdout if r.returncode == 0 else ""


def name_parts(path):
    """Title and date, from a name such as '2026-12-29 Quantum strings.pdf'."""
    stem, date = path.stem, None
    m = DATED.match(stem)
    if m:
        try:
            datetime.date.fromisoformat(m[1])
            date, stem = m[1], m[2]
        except ValueError:
            pass
    if not date:
        added = run("git", "log", "--follow", "--diff-filter=A", "--format=%as", "--", str(path.relative_to(ROOT)))
        date = added.split()[-1] if added.split() else datetime.date.today().isoformat()
    return stem.replace("_", " ").strip(), date


def in_progress(folder):
    """A folder with this name, at any depth, marks unfinished work."""
    return re.sub(r"[\W_]+", " ", folder).strip().lower() in ("in progress", "en proceso", "en progreso")


used = set()


def slug(path):
    s = unicodedata.normalize("NFKD", DATED.sub(r"\2", path.stem)).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:60] or "item"
    if s in used:
        s += "-" + hashlib.sha1(str(path.relative_to(ROOT)).encode()).hexdigest()[:6]
    used.add(s)
    return s


def visible(folder):
    if not folder.exists():
        return []
    return sorted(p for p in folder.rglob("*")
                  if p.is_file() and not any(x.startswith(".") for x in p.relative_to(folder).parts))


def build_files():
    rows = []
    for p in visible(ROOT / "files"):
        rel = p.relative_to(ROOT)
        if p.name.endswith(".note.txt"):
            continue
        kind = KINDS.get(p.suffix.lower())
        title, date = name_parts(p)
        note = p.with_name(p.stem + ".note.txt")
        row = {"id": slug(p), "title": title, "date": date, "kind": kind or "other",
               "cat": next((x.replace("_", " ") for x in rel.parts[1:-1] if not in_progress(x)), ""),
               "wip": any(in_progress(x) for x in rel.parts[1:-1]),
               "note": note.read_text("utf-8", "replace").strip() if note.exists() else "",
               "file": p.name, "size": p.stat().st_size, "url": quote(rel.as_posix()), "thumb": "", "pages": 0}
        if kind == "pdf":
            m = re.search(r"^Pages:\s+(\d+)", run("pdfinfo", str(p)), re.M)
            row["pages"] = int(m[1]) if m else 0
            t = OUT / "thumbs" / row["id"]
            run("pdftoppm", "-jpeg", "-f", "1", "-l", "1", "-singlefile", "-scale-to-x", "520", "-scale-to-y", "-1", str(p), str(t))
            if t.with_name(t.name + ".jpg").exists():
                row["thumb"] = f"thumbs/{row['id']}.jpg"
        elif kind == "image":
            row["thumb"] = row["url"]
        rows.append(row)
    return rows


def build_posts():
    rows = []
    for p in visible(ROOT / "posts"):
        if p.suffix.lower() != ".md" or any(in_progress(x) for x in p.relative_to(ROOT).parts):
            continue
        title, date = name_parts(p)
        text = p.read_text("utf-8", "replace").lstrip("\ufeff").strip()
        m = re.match(r"#\s+(.+?)\s*(?:\n|$)", text)
        if m:
            title, text = m[1], text[m.end():].strip()
        rows.append({"id": slug(p), "title": title, "date": date, "text": text})
    return rows


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    (OUT / "thumbs").mkdir(parents=True)
    for d in ("files", "posts", "vendor"):
        if (ROOT / d).exists():
            shutil.copytree(ROOT / d, OUT / d, ignore=shutil.ignore_patterns(".*", "*.note.txt"))
    prof = json.loads((ROOT / "profile.json").read_text("utf-8"))
    data = {"profile": prof, "files": build_files(), "posts": build_posts()}
    e = lambda s: html.escape(str(s or ""), quote=True)
    listing = "".join(f'<li><a href="{e(f["url"])}">{e(f["title"])}</a></li>' for f in data["files"])
    page = (ROOT / "template" / "index.html").read_text("utf-8")
    for key, value in {"{{NAME}}": e(prof["name"]), "{{ABOUT}}": e(prof.get("about")),
                       "{{PLACE}}": e(prof.get("affiliation")), "{{LISTING}}": listing,
                       "{{DATA}}": json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")}.items():
        page = page.replace(key, value)
    (OUT / "index.html").write_text(page, "utf-8")
    print(f"Built {len(data['files'])} files and {len(data['posts'])} posts into _site/")


if __name__ == "__main__":
    main()
