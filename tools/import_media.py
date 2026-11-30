#!/usr/bin/env python3
"""
Import raw project media into projects/<slug>/ in web-ready form.

    python tools/import_media.py <source-folder> <slug>

Source folder layout (anything else is ignored):
    photos / renders  .jpg .jpeg .png .webp .bmp .tif .tiff  -> media/<name>.webp (+ .thumb.webp)
    animations        .gif                                    -> media/<name>.webp (animated)
    videos            .mp4 .mov .webm .mkv .avi .m4v           -> media/<name>.mp4 (+ .poster.webp)
                                                                 (needs ffmpeg; without it .mp4/.webm
                                                                 under 45 MB are copied as they are)
    downloads         any file inside a "files" or "dosyalar" subfolder -> files/<name>

Existing outputs are overwritten. Originals are never modified.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

from PIL import Image, ImageOps, ImageSequence

ROOT = Path(__file__).resolve().parent.parent
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}
VIDEO_EXT = {".mp4", ".mov", ".webm", ".mkv", ".avi", ".m4v"}
FILE_DIRS = {"files", "dosyalar"}
FULL, THUMB = 2000, 900
MAX_COPY_MB = 45


def slugify(name: str) -> str:
    name = name.translate(str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU"))
    name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "file"


def fit(img: Image.Image, size: int) -> Image.Image:
    img = img.copy()
    img.thumbnail((size, size), Image.LANCZOS)
    return img


def trim_transparent(im: Image.Image, pad: float = 0.04) -> Image.Image:
    """Crop empty transparent margins (e.g. 3D renders) so the object fills its frame."""
    if im.mode != "RGBA":
        return im
    bbox = im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
    if not bbox:
        return im
    p = int(max(bbox[2] - bbox[0], bbox[3] - bbox[1]) * pad)
    return im.crop((max(bbox[0] - p, 0), max(bbox[1] - p, 0),
                    min(bbox[2] + p, im.width), min(bbox[3] + p, im.height)))


def save_image(src: Path, out: Path) -> None:
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im)
        im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB")
        im = trim_transparent(im)
        fit(im, FULL).save(out / f"{slugify(src.stem)}.webp", "WEBP", quality=84, method=6)
        fit(im, THUMB).save(out / f"{slugify(src.stem)}.thumb.webp", "WEBP", quality=80, method=6)


def save_gif(src: Path, out: Path) -> None:
    with Image.open(src) as im:
        frames, durations = [], []
        for frame in ImageSequence.Iterator(im):
            frames.append(fit(frame.convert("RGBA"), 1280))
            durations.append(frame.info.get("duration", 80))
    for name, size in ((f"{slugify(src.stem)}.webp", 1280), (f"{slugify(src.stem)}.thumb.webp", THUMB)):
        seq = [fit(f, size) for f in frames]
        seq[0].save(out / name, "WEBP", save_all=True, append_images=seq[1:], duration=durations,
                    loop=0, quality=78, method=4)


def save_video(src: Path, out: Path) -> None:
    stem = slugify(src.stem)
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg:
        subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-i", str(src),
                        "-vf", "scale='min(1920,iw)':-2:out_range=tv,format=yuv420p", "-color_range", "tv", "-c:v", "libx264", "-crf", "26",
                        "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                        "-c:a", "aac", "-b:a", "128k", str(out / f"{stem}.mp4")], check=True)
        subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-ss", "1", "-i", str(src),
                        "-frames:v", "1", "-vf", f"scale='min({FULL},iw)':-2",
                        str(out / f"{stem}.poster.webp")], check=True)
        return
    size_mb = src.stat().st_size / 1e6
    if src.suffix.lower() in {".mp4", ".webm"} and size_mb <= MAX_COPY_MB:
        shutil.copy2(src, out / f"{stem}{src.suffix.lower()}")
        print(f"  ! ffmpeg not found: copied {src.name} without re-encoding")
    else:
        print(f"  ! SKIPPED {src.name}: needs ffmpeg to convert ({size_mb:.0f} MB, {src.suffix})")


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src, slug = Path(sys.argv[1]).expanduser(), sys.argv[2]
    project = ROOT / "projects" / slug
    media, files = project / "media", project / "files"
    media.mkdir(parents=True, exist_ok=True)
    for path in sorted(p for p in src.rglob("*") if p.is_file() and not p.name.startswith(".")):
        rel_parts = {part.lower() for part in path.relative_to(src).parts[:-1]}
        ext = path.suffix.lower()
        print("-", path.relative_to(src))
        if rel_parts & FILE_DIRS:
            files.mkdir(exist_ok=True)
            size_mb = path.stat().st_size / 1e6
            if size_mb > 95:
                print(f"  ! SKIPPED: {size_mb:.0f} MB is over GitHub's 100 MB file limit")
                continue
            shutil.copy2(path, files / (slugify(path.stem) + ext))
        elif ext == ".gif":
            save_gif(path, media)
        elif ext in IMAGE_EXT:
            save_image(path, media)
        elif ext in VIDEO_EXT:
            save_video(path, media)
        else:
            print("  (ignored)")
    print(f"done -> {project.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
