#!/usr/bin/env python3
"""Builds the site into _site/ from files/, posts/ and profile.json.
Needs Python 3 with pillow and pillow-heif, git, and poppler-utils."""
import datetime, hashlib, html, json, re, shutil, subprocess, unicodedata
from pathlib import Path
from urllib.parse import quote, unquote

from PIL import Image, ImageOps

try:
    from pillow_heif import register_heif_opener
    register_heif_opener()
except ImportError:
    print("pillow-heif is not installed, so iPhone .heic photos will be left out")

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "_site"
PHOTOS = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif"}
WIDEST = 2000  # pixels, for photos on the site
KINDS = {".pdf": "pdf", ".png": "image", ".jpg": "image", ".jpeg": "image", ".gif": "image",
         ".webp": "image", ".heic": "image", ".heif": "image", ".svg": "image", ".mp4": "video", ".webm": "video", ".md": "md",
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


def web_name(name):
    """iPhone photos are converted, because most browsers can't show .heic."""
    return re.sub(r"\.hei[cf]$", ".jpg", name, flags=re.I)


def copy_photo(src, dst, widest=WIDEST):
    """Writes a smaller copy without the hidden data in photos (place, phone, time).
    A photo that can't be read is left out rather than copied with that data in it."""
    try:
        with Image.open(src) as im:
            im = ImageOps.exif_transpose(im)
            im.thumbnail((widest, widest))
            fmt = {".png": "PNG", ".webp": "WEBP"}.get(dst.suffix.lower(), "JPEG")
            if fmt == "JPEG":
                im = im.convert("RGB")
            colour = im.info.get("icc_profile")  # keeps the colours right, and says nothing about you
            clean = Image.new(im.mode, im.size)
            if im.mode == "P":
                clean = im.convert("RGBA")
                clean.info = {}
            else:
                clean.paste(im)
            clean.save(dst, fmt, icc_profile=colour, **({} if fmt == "PNG" else {"quality": 86}))
    except Exception as err:
        print(f"::warning::Left out {src.relative_to(ROOT)}: {err}")
        dst.unlink(missing_ok=True)


def copy_folder(name):
    for p in visible(ROOT / name):
        if p.name.endswith(".note.txt") or (name == "posts" and p.suffix.lower() == ".md"):
            continue
        dst = OUT / p.relative_to(ROOT)
        if name == "posts" and any(in_progress(x) for x in p.relative_to(ROOT).parts):
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        if p.suffix.lower() in PHOTOS:
            copy_photo(p, dst.with_name(web_name(dst.name)))
        else:
            shutil.copy2(p, dst)


def build_banner():
    """The picture behind the top of the home page: banner.jpg, or any other photo type."""
    for p in sorted(ROOT.glob("banner.*")):
        if p.suffix.lower() in PHOTOS:
            copy_photo(p, OUT / web_name(p.name), 2400)
            if (OUT / web_name(p.name)).exists():
                return f'<img src="{quote(web_name(p.name))}" alt="">'
    return ""


def credit(c):
    """The photographer's credit at the bottom of the page, from banner_credit in profile.json."""
    if not c or not c.get("text"):
        return ""
    e = lambda s: html.escape(str(s or ""), quote=True)
    link = lambda t, u: f'<a href="{e(u)}">{e(t)}</a>' if str(u or "").startswith("https://") else e(t)
    return "<small>" + link(c["text"], c.get("url")) + (", " + link(c["license"], c.get("license_url")) if c.get("license") else "") + "</small>"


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
               "file": web_name(p.name), "size": p.stat().st_size, "url": quote(web_name(rel.as_posix())), "thumb": "", "pages": 0}
        if kind == "pdf":
            m = re.search(r"^Pages:\s+(\d+)", run("pdfinfo", str(p)), re.M)
            row["pages"] = int(m[1]) if m else 0
            t = OUT / "thumbs" / row["id"]
            run("pdftoppm", "-jpeg", "-f", "1", "-l", "1", "-singlefile", "-scale-to-x", "520", "-scale-to-y", "-1", str(p), str(t))
            if t.with_name(t.name + ".jpg").exists():
                row["thumb"] = f"thumbs/{row['id']}.jpg"
        elif kind == "image":
            if not (OUT / web_name(rel.as_posix())).exists():
                continue
            row["thumb"] = row["url"]
        rows.append(row)
    return rows


IMAGE = re.compile(r"!\[([^\]]*)\]\(([^()\n]+\.(?:jpe?g|png|gif|webp|svg|heic|heif)>?)\s*\)", re.I)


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
        text = IMAGE.sub(lambda i: f"![{i[1]}]({quote(unquote(web_name(i[2].strip().strip('<>'))), safe='/:?=&%#')})", text)
        folder = p.parent.relative_to(ROOT).as_posix() + "/"
        first = next((i[2] for i in IMAGE.finditer(text) if not re.match(r"[a-z]+:", i[2])), "")
        cover = "" if not first else first if first.startswith(("posts/", "files/")) else quote(folder) + first
        if cover and not (OUT / unquote(cover)).exists():
            print(f"::warning::{p.relative_to(ROOT)} uses a picture that isn't there: {unquote(first)}")
            cover = ""
        rel = p.relative_to(ROOT)
        rows.append({"id": slug(p), "title": title, "date": date, "text": text, "dir": quote(folder), "cover": cover,
                     "topic": rel.parts[1].replace("_", " ") if len(rel.parts) > 2 else ""})
    return rows


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    (OUT / "thumbs").mkdir(parents=True)
    shutil.copytree(ROOT / "vendor", OUT / "vendor")
    copy_folder("files")
    copy_folder("posts")
    prof = json.loads((ROOT / "profile.json").read_text("utf-8"))
    data = {"profile": prof, "files": build_files(), "posts": build_posts()}
    key = str(prof.pop("contact_key", "") or "").strip()
    if key and not re.fullmatch(r"[A-Za-z0-9-]{16,64}", key):
        print("::warning::contact_key in profile.json is not a Web3Forms key (never put an email address there), so the contact form is off")
        key = ""
    e = lambda s: html.escape(str(s or ""), quote=True)
    listing = "".join(f'<li><a href="{e(f["url"])}">{e(f["title"])}</a></li>' for f in data["files"])
    page = (ROOT / "template" / "index.html").read_text("utf-8")
    for key, value in {"{{NAME}}": e(prof["name"]), "{{ABOUT}}": e(prof.get("about")),
                       "{{PLACE}}": e(prof.get("affiliation")), "{{TAGLINE}}": e(prof.get("tagline")),
                       "{{BANNER}}": build_banner(), "{{CREDIT}}": credit(prof.get("banner_credit")), "{{CONTACT_KEY}}": e(key), "{{NO_CONTACT}}": "" if key else " hidden", "{{LISTING}}": listing,
                       "{{DATA}}": json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")}.items():
        page = page.replace(key, value)
    (OUT / "index.html").write_text(page, "utf-8")
    print(f"Built {len(data['files'])} files and {len(data['posts'])} posts into _site/")


if __name__ == "__main__":
    main()
