"""copies the kit (../brand ../memes ../threads ../stickers ../gifs ../videos) into site/assets/ and writes
site/assets/manifest.js (window.DUGGY). renders whatever exists right now; missing folders = empty lists.
the site gets light copies, the kit keeps the originals: grid thumbs only where they beat the original, 480px
h264 previews for the gif grid, 720p h264 reels/trailers + small jpg posters (needs imageio_ffmpeg; without it
the original videos are copied as-is). everything is cached by mtime, so re-runs only redo what changed.
run: python build.py   (re-run any time new memes/stickers/gifs land)"""
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

from PIL import Image

try:
    import imageio_ffmpeg
    FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
except Exception:  # no ffmpeg = site serves the original videos
    FFMPEG = None

SITE = Path(__file__).resolve().parent
KIT = SITE.parent
ASSETS = SITE / "assets"
IMG = (".png", ".jpg", ".jpeg", ".gif", ".webp")
SKIP = re.compile(r"(contact[-_]?sheet|^sheet|preview|strip)", re.I)
# alt text for kit folders that ship without a manifest (screen readers + the gallery tiles)
EXTRA_ALT = {
    "threads": {
        "01_greentext.png": "fake /biz/ thread \"duggy thread\": greentext about duggy digging for gold while everyone on /biz/ digs for the bottom. replies: kek what is this dog doing / duggy dig for gold so u dont have to",
        "02_bottom_signal.png": "fake /biz/ thread \"is duggy the bottom signal?\": every time the chart dumps this dog shows up in a hole. replies: it means he's digging for it / anon he IS the bottom",
        "03_mfw.png": "fake /biz/ thread: greentext ending in he says he'll find the bottom for me, he is not coming back up. mfw. reply: this is the most honest dog on this board",
        "04_what_dig.png": "fake /biz/ thread \"what is duggy digging for\": serious question. replies: the bottom / bones probably / he doesn't know either. that's the point / duggy dig. duggy no ask why.",
        "05_post_duggy.png": "fake /biz/ thread \"post ur duggy\": anons reply with duggy memes. gm frens / every day is dig day",
    },
}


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
    prune(dest_dir, keep)
    return keep


def prune(folder, keep):
    """drop files in folder that this build didn't make"""
    for d in folder.iterdir():
        if d.is_file() and d.name not in keep:
            d.unlink()


def fresh(dest, src):
    """dest was made by this build from this version of src (plain copy2 copies carry src's mtime, so they don't count)"""
    return dest.exists() and dest.stat().st_mtime > src.stat().st_mtime


def encode(src, dest, max_w, crf, audio=True):
    """site copy of a video or gif: h264 mp4, at most max_w wide (never upscaled), moov up front so it starts fast.
    if it doesn't come out clearly smaller than an mp4 original, the original is copied instead. False = no ffmpeg."""
    if fresh(dest, src):
        return True
    if not FFMPEG:
        return False
    tmp = dest.with_name(dest.stem + ".tmp.mp4")
    cmd = [FFMPEG, "-v", "error", "-y", "-i", str(src), "-vf", f"scale='min(iw,{max_w})':-2:flags=lanczos,format=yuv420p",
           "-c:v", "libx264", "-preset", "slow", "-tune", "animation", "-crf", str(crf), "-movflags", "+faststart"]
    cmd += ["-c:a", "aac", "-b:a", "96k"] if audio else ["-an"]
    r = subprocess.run(cmd + [str(tmp)], capture_output=True, text=True)
    if r.returncode or not tmp.exists():
        print(f"  ! ffmpeg failed on {src.name}: {r.stderr.strip()[-300:]}")
        tmp.unlink(missing_ok=True)
        return False
    if src.suffix.lower() == ".mp4" and tmp.stat().st_size > src.stat().st_size * 0.9:
        tmp.unlink()
        shutil.copyfile(src, dest)
    else:
        os.replace(tmp, dest)
    return True


def poster(src, dest, max_w, quality=82):
    """small progressive jpg poster (the kit ones are full 1080p)"""
    if fresh(dest, src):
        return
    with Image.open(src) as im:
        im = im.convert("RGB")
        im.thumbnail((max_w, max_w * 4), Image.LANCZOS)
        im.save(dest, quality=quality, optimize=True, progressive=True)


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
    """[{src, title, alt?, thumb?}] for an image folder: manifest order first, then extra numbered image files (any image
    if there's no manifest). un-numbered extras next to a manifest (pack icons etc) are skipped.
    thumb only when it's clearly lighter: flat ms paint art often packs smaller at full size than smoothed down."""
    folder = KIT / section
    if not folder.is_dir():
        return []
    entries, seen = [], set()
    manifest = load_manifest(folder)
    extra_alt = EXTRA_ALT.get(section, {})
    for d in manifest:
        name = Path(pick(d, "file", "src", "png", "image", "path")).name
        if name and (folder / name).is_file() and name not in seen:
            seen.add(name)
            entries.append((folder / name, pick(d, *text_keys), pick(d, "alt", "description")))
    for f in sorted(folder.iterdir()):
        if f.suffix.lower() in IMG and f.name not in seen and not SKIP.search(f.stem) and (not manifest or f.name[0].isdigit()):
            seen.add(f.name)
            entries.append((f, "", ""))
    sync([f for f, _, _ in entries], ASSETS / section)
    thumbs = ASSETS / section / "t"
    thumbs.mkdir(exist_ok=True)
    out, keep = [], set()
    for f, text, alt in entries:
        with Image.open(f) as im:
            w, h = im.size
            item = {"src": rel(ASSETS / section / f.name), "title": text or title_from(f.name),
                    "file": f.name, "w": w, "h": h}
            alt = alt or extra_alt.get(f.name, "")
            if alt:
                item["alt"] = alt
            if w > thumb_w + 40 and f.suffix.lower() != ".gif":
                t = thumbs / (f.stem + ".png")
                if not fresh(t, f):
                    tm = im.convert("RGBA")
                    tm.thumbnail((thumb_w, thumb_w * h // w), Image.LANCZOS)
                    if tm.getchannel("A").getextrema()[0] < 255:
                        tm.quantize(128, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(t, optimize=True)
                    else:
                        tm.convert("RGB").quantize(96, dither=Image.Dither.NONE).save(t, optimize=True)
                if t.stat().st_size < f.stat().st_size * 0.8:
                    keep.add(t.name)
                    item["thumb"] = rel(t)
        out.append(item)
    prune(thumbs, keep)
    if not keep:
        thumbs.rmdir()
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
    thumbs, previews = ASSETS / "gifs" / "t", ASSETS / "gifs" / "v"
    thumbs.mkdir(exist_ok=True)
    previews.mkdir(exist_ok=True)
    keep, keep_v = set(), set()
    for g, mp4, text in entries:
        src = folder / g
        item = {"src": f"assets/gifs/{g}", "title": text or title_from(g), "file": g, "alt": alts.get(g, "")}
        # still first frame for the grid; a light h264 loop plays on hover / in the lightbox. the .gif is only the download
        t = thumbs / (Path(g).stem + ".png")
        keep.add(t.name)
        with Image.open(src) as im:
            item["w"], item["h"] = im.size
            if not fresh(t, src):
                im.seek(0)
                im.convert("RGB").quantize(128, dither=Image.Dither.NONE).save(t, optimize=True)
        item["thumb"] = rel(t)
        p = previews / (Path(g).stem + ".mp4")
        if encode(src, p, 480, 26, audio=False) or p.exists():
            keep_v.add(p.name)
            item["play"] = rel(p)
        if mp4:
            item["mp4"] = f"assets/gifs/{mp4}"
        out.append(item)
    prune(thumbs, keep)
    prune(previews, keep_v)
    return out


def site_video(v, dest_dir):
    """720p h264 copy of a kit video for the site (play + save). no ffmpeg: the original, copied once."""
    d = dest_dir / v.name
    if not encode(v, d, 720, 24) and not d.exists():
        shutil.copy2(v, d)
    return d


def reels():
    """videos/reels/*.mp4 (+ same-stem poster .jpg/.png, manifest.json [{file, caption, length_s}])."""
    folder = KIT / "videos" / "reels"
    if not folder.is_dir():
        return []
    meta = {Path(pick(d, "file", "mp4", "src")).name: d for d in load_manifest(folder)}
    order = [n for n in meta if (folder / n).is_file()] + sorted(p.name for p in folder.glob("*.mp4") if p.name not in meta)
    out, keep = [], set()
    dest = ASSETS / "reels"
    dest.mkdir(parents=True, exist_ok=True)
    for name in order:
        v = folder / name
        d = meta.get(name, {})
        src_poster = Path(pick(d, "poster", "jpg", "image")).name
        src_poster = folder / src_poster if src_poster and (folder / src_poster).is_file() else next(
            (folder / (v.stem + ext) for ext in (".jpg", ".jpeg", ".png", "-poster.jpg", "-poster.png") if (folder / (v.stem + ext)).is_file()), None)
        out_v = site_video(v, dest)
        keep.add(out_v.name)
        out_p = None
        if src_poster:
            out_p = dest / (v.stem + ".jpg")
            poster(src_poster, out_p, 540)
            keep.add(out_p.name)
        length = d.get("length_s")
        out.append({"src": rel(out_v), "file": v.name, "title": pick(d, "caption", "text", "title") or title_from(v.name),
                    "alt": pick(d, "alt", "description"), "poster": rel(out_p) if out_p else "",
                    "length": round(float(length)) if isinstance(length, (int, float)) else None,
                    "mb": round(out_v.stat().st_size / 1e6, 1)})
    prune(dest, keep)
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
    out, keep = [], set()
    dest = ASSETS / "videos"
    dest.mkdir(parents=True, exist_ok=True)
    for v in mp4s:
        vertical = bool(re.search(r"(916|vert|reel|tiktok|story)", v.stem, re.I))
        src_poster = next((p for p in posters if p.stem in (v.stem, v.stem + "-poster")), None)
        out_p = None
        if src_poster is None and vertical:  # a tall cut sharing the square poster gets its own end card instead
            fp = dest / (v.stem + "-poster.jpg")
            if end_card(v, fp, 540):
                out_p = fp
        if src_poster is None and out_p is None:  # e.g. duggy-trailer-916.mp4 shares duggy-trailer-poster.jpg
            src_poster = next((p for p in posters if "poster" in p.stem and v.stem.startswith(p.stem.replace("-poster", ""))), None)
        if src_poster is not None:
            out_p = dest / (src_poster.stem + ".jpg")
            poster(src_poster, out_p, 720)
        if out_p:
            keep.add(out_p.name)
        out_v = site_video(v, dest)
        keep.add(out_v.name)
        out.append({"src": rel(out_v), "file": v.name, "title": title_from(v.name),
                    "poster": rel(out_p) if out_p else "", "vertical": vertical,
                    "mb": round(out_v.stat().st_size / 1e6, 1)})
    prune(dest, keep)
    out.sort(key=lambda d: (d["vertical"], "trailer" not in d["file"], d["file"]))
    return out


def end_card(v, dest, max_w):
    """jpg poster from the video's last second (the trailers end on the logo card). False = no ffmpeg / it failed."""
    if fresh(dest, v):
        return True
    if not FFMPEG:
        return dest.exists()
    tmp = dest.with_name(dest.stem + ".tmp.png")
    r = subprocess.run([FFMPEG, "-v", "error", "-y", "-sseof", "-0.5", "-i", str(v), "-frames:v", "1", str(tmp)], capture_output=True, text=True)
    if r.returncode or not tmp.exists():
        print(f"  ! no end card from {v.name}: {r.stderr.strip()[-300:]}")
        return dest.exists()
    poster(tmp, dest, max_w)
    tmp.unlink()
    return True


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
