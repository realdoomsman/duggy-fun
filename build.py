"""copies the kit (../brand ../memes ../threads ../stickers ../gifs ../videos) into site/assets/ and writes
site/assets/manifest.js (window.DUGGY). renders whatever exists right now; missing folders = empty lists.
run: python build.py   (re-run any time new memes/stickers/gifs land)"""
import json
import re
import shutil
from pathlib import Path

from PIL import Image

SITE = Path(__file__).resolve().parent
KIT = SITE.parent
ASSETS = SITE / "assets"
IMG = (".png", ".jpg", ".jpeg", ".gif", ".webp")
SKIP = re.compile(r"(contact[-_]?sheet|^sheet|preview|strip)", re.I)


def title_from(name):
    """'03_layers.png' -> 'layers'"""
    stem = Path(name).stem
    stem = re.sub(r"^\d+[_-]*", "", stem)
    return stem.replace("_", " ").replace("-", " ").strip() or Path(name).stem


def rel(p):
    return p.relative_to(SITE).as_posix()


def sync(src_files, dest_dir):
    """copy files into dest_dir (only when changed) and drop stale files there."""
    dest_dir.mkdir(parents=True, exist_ok=True)
    keep = set()
    for f in src_files:
        d = dest_dir / f.name
        keep.add(d.name)
        s = f.stat()
        if not d.exists() or d.stat().st_size != s.st_size or d.stat().st_mtime < s.st_mtime:
            shutil.copy2(f, d)
    for d in dest_dir.iterdir():
        if d.is_file() and d.name not in keep:
            d.unlink()
    return keep


def load_manifest(folder):
    mf = folder / "manifest.json"
    if not mf.exists():
        return []
    try:
        data = json.loads(mf.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        print(f"  ! {mf} unreadable ({e}); scanning folder instead")
        return []
    if isinstance(data, dict):
        data = next((v for v in data.values() if isinstance(v, list)), [])
    return [d if isinstance(d, dict) else {"file": d} for d in data if isinstance(d, (dict, str))]


def pick(d, *keys):
    for k in keys:
        v = d.get(k)
        if isinstance(v, str) and v.strip():
            return v.strip()
    return ""


def images(section, text_keys=("caption", "text", "title", "alt"), thumb_w=480):
    """[{src, title}] for an image folder: manifest order first, then extra numbered image files (any image if there's
    no manifest). un-numbered extras next to a manifest (pack icons etc) are skipped."""
    folder = KIT / section
    if not folder.is_dir():
        return []
    entries, seen = [], set()
    manifest = load_manifest(folder)
    for d in manifest:
        name = Path(pick(d, "file", "src", "png", "image", "path")).name
        if name and (folder / name).is_file() and name not in seen:
            seen.add(name)
            entries.append((folder / name, pick(d, *text_keys)))
    for f in sorted(folder.iterdir()):
        if f.suffix.lower() in IMG and f.name not in seen and not SKIP.search(f.stem) and (not manifest or f.name[0].isdigit()):
            seen.add(f.name)
            entries.append((f, ""))
    sync([f for f, _ in entries], ASSETS / section)
    thumbs = ASSETS / section / "t"
    thumbs.mkdir(exist_ok=True)
    out, keep = [], set()
    for f, text in entries:
        with Image.open(f) as im:
            w, h = im.size
            item = {"src": rel(ASSETS / section / f.name), "title": text or title_from(f.name),
                    "file": f.name, "w": w, "h": h}
            if w > thumb_w + 40 and f.suffix.lower() != ".gif":
                t = thumbs / (f.stem + ".png")
                keep.add(t.name)
                if not t.exists() or t.stat().st_mtime < f.stat().st_mtime:
                    tm = im.convert("RGBA")
                    tm.thumbnail((thumb_w, thumb_w * h // w), Image.LANCZOS)
                    if tm.getchannel("A").getextrema()[0] < 255:
                        tm.save(t, optimize=True)
                    else:
                        tm.convert("RGB").quantize(96, dither=Image.NONE).save(t, optimize=True)
                item["thumb"] = rel(t)
        out.append(item)
    for t in thumbs.iterdir():
        if t.name not in keep:
            t.unlink()
    return out

def gifs():
    folder = KIT / "gifs"
    if not folder.is_dir():
        return []
    entries, seen, alts = [], set(), {}
    for d in load_manifest(folder):
        g = Path(pick(d, "gif", "file", "src")).name
        if not g or not (folder / g).is_file() or g in seen:
            continue
        mp4 = Path(pick(d, "mp4", "video")).name
        if not mp4 and (folder / (Path(g).stem + ".mp4")).is_file():
            mp4 = Path(g).stem + ".mp4"
        seen.add(g)
        entries.append((g, mp4 if mp4 and (folder / mp4).is_file() else "", pick(d, "text", "caption", "title")))
        alts[g] = pick(d, "alt", "description")
    for f in sorted(folder.glob("*.gif")):
        if f.name not in seen and not SKIP.search(f.stem):
            mp4 = f.stem + ".mp4"
            entries.append((f.name, mp4 if (folder / mp4).is_file() else "", ""))
    files = [folder / g for g, _, _ in entries] + [folder / m for _, m, _ in entries if m]
    sync(files, ASSETS / "gifs")
    out = []
    thumbs = ASSETS / "gifs" / "t"
    thumbs.mkdir(exist_ok=True)
    keep = set()
    for g, mp4, text in entries:
        item = {"src": f"assets/gifs/{g}", "title": text or title_from(g), "file": g, "alt": alts.get(g, "")}
        # still first frame for the grid (the gif itself only loads on hover / in the lightbox)
        t = thumbs / (Path(g).stem + ".png")
        keep.add(t.name)
        with Image.open(folder / g) as im:
            item["w"], item["h"] = im.size
            if not t.exists() or t.stat().st_mtime < (folder / g).stat().st_mtime:
                im.seek(0)
                fr = im.convert("RGB")
                fr.thumbnail((360, 360), Image.NEAREST)
                fr.quantize(64, dither=Image.NONE).save(t, optimize=True)
        item["thumb"] = rel(t)
        if mp4:
            item["mp4"] = f"assets/gifs/{mp4}"
        out.append(item)
    for t in thumbs.iterdir():
        if t.name not in keep:
            t.unlink()
    return out


def reels():
    """videos/reels/*.mp4 (+ same-stem poster .jpg/.png, manifest.json [{file, caption, length_s}])."""
    folder = KIT / "videos" / "reels"
    if not folder.is_dir():
        return []
    meta = {Path(pick(d, "file", "mp4", "src")).name: d for d in load_manifest(folder)}
    order = [n for n in meta if (folder / n).is_file()] + sorted(p.name for p in folder.glob("*.mp4") if p.name not in meta)
    out, files = [], []
    for name in order:
        v = folder / name
        d = meta.get(name, {})
        poster = Path(pick(d, "poster", "jpg", "image")).name
        poster = folder / poster if poster and (folder / poster).is_file() else next(
            (folder / (v.stem + ext) for ext in (".jpg", ".jpeg", ".png", "-poster.jpg", "-poster.png") if (folder / (v.stem + ext)).is_file()), None)
        files.append(v)
        if poster:
            files.append(poster)
        length = d.get("length_s")
        out.append({"src": f"assets/reels/{v.name}", "file": v.name, "title": pick(d, "caption", "text", "title") or title_from(v.name),
                    "poster": f"assets/reels/{poster.name}" if poster else "",
                    "length": round(float(length)) if isinstance(length, (int, float)) else None,
                    "mb": round(v.stat().st_size / 1e6, 1)})
    sync(files, ASSETS / "reels")
    return out


def article():
    cover = KIT / "x" / "article-img" / "cover.png"
    if not cover.is_file():
        return ""
    dest = ASSETS / "article-cover.jpg"
    if not dest.exists() or dest.stat().st_mtime < cover.stat().st_mtime:
        with Image.open(cover) as im:
            im = im.convert("RGB")
            im.thumbnail((900, 900), Image.LANCZOS)
            im.save(dest, quality=86, optimize=True)
    return rel(dest)


def videos():
    folder = KIT / "videos"
    if not folder.is_dir():
        return []
    mp4s = sorted(folder.glob("*.mp4"))
    posters = [p for p in folder.iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png")]
    out, files = [], list(mp4s)
    for v in mp4s:
        poster = next((p for p in posters if p.stem in (v.stem, v.stem + "-poster")), None)
        if poster is None:  # e.g. duggy-trailer-916.mp4 shares duggy-trailer-poster.jpg
            poster = next((p for p in posters if "poster" in p.stem and v.stem.startswith(p.stem.replace("-poster", ""))), None)
        if poster is not None and poster not in files:
            files.append(poster)
        vertical = bool(re.search(r"(916|vert|reel|tiktok|story)", v.stem, re.I))
        out.append({"src": f"assets/videos/{v.name}", "file": v.name, "title": title_from(v.name),
                    "poster": f"assets/videos/{poster.name}" if poster else "", "vertical": vertical,
                    "mb": round(v.stat().st_size / 1e6, 1)})
    sync(files, ASSETS / "videos")
    out.sort(key=lambda d: (d["vertical"], "trailer" not in d["file"], d["file"]))
    return out


def brand():
    folder = KIT / "brand"
    files = [f for f in sorted(folder.iterdir()) if f.suffix.lower() in IMG] if folder.is_dir() else []
    sync(files, ASSETS / "brand")
    out = {f.stem: f"assets/brand/{f.name}" for f in files}
    # favicons from the coin image (head big) or the pfp
    src = next((folder / n for n in ("coin-1000.png", "pfp.png", "pfp-400.png") if (folder / n).is_file()), None)
    if src:
        with Image.open(src) as im:
            im = im.convert("RGBA")
            for size, name in ((32, "favicon-32.png"), (64, "favicon-64.png"), (180, "apple-touch-icon.png")):
                im.resize((size, size), Image.LANCZOS).save(ASSETS / name, optimize=True)
    return out


def main():
    ASSETS.mkdir(exist_ok=True)
    data = {
        "brand": brand(),
        "memes": images("memes"),
        "comics": images("comics", thumb_w=960),
        "threads": images("threads"),
        "stickers": images("stickers", ("text", "caption", "title", "alt")),
        "gifs": gifs(),
        "videos": videos(),
        "reels": reels(),
        "article": article(),
    }
    js = "// generated by build.py. do not edit by hand; re-run python build.py\nwindow.DUGGY = " + \
        json.dumps(data, indent=1, ensure_ascii=False) + ";\n"
    (ASSETS / "manifest.js").write_text(js, encoding="utf-8")
    print("built assets/manifest.js:", ", ".join(f"{k} {len(v) if isinstance(v, (list, dict)) else repr(v)}" for k, v in data.items()))


if __name__ == "__main__":
    main()
