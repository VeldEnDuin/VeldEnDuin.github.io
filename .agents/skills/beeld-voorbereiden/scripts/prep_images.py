#!/usr/bin/env python3
"""Prepare and validate website images for Camping Veld & Duin.

Prepare mode (default):
    prep_images.py <inputs...> --out <target_dir> [--max-size 1920] [--quality 85] [--keep-names]

Check mode:
    prep_images.py --check <paths...> [--max-size 1920] [--max-kb 1500]
"""

from __future__ import annotations

import argparse
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import zipfile
from pathlib import Path
from typing import Iterable, List, Optional, Tuple

SUPPORTED_EXTS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp",
    ".heic",
    ".heif",
    ".bmp",
    ".tif",
    ".tiff",
}

try:
    from PIL import Image, ImageOps  # type: ignore

    HAS_PIL = True
except ImportError:
    Image = None  # type: ignore
    ImageOps = None  # type: ignore
    HAS_PIL = False


def find_imagemagick() -> Optional[str]:
    for cmd in ("magick", "convert"):
        if shutil.which(cmd):
            return cmd
    return None


def find_identify() -> Optional[str]:
    if shutil.which("magick"):
        return "magick"
    if shutil.which("identify"):
        return "identify"
    return None


def sanitize_stem(stem: str) -> str:
    normalized = unicodedata.normalize("NFKD", stem)
    ascii_text = normalized.encode("ascii", "ignore").decode("ascii")
    ascii_text = ascii_text.lower()
    ascii_text = re.sub(r"[^a-z0-9_-]+", "-", ascii_text)
    ascii_text = re.sub(r"-{2,}", "-", ascii_text)
    ascii_text = ascii_text.strip("-_")
    return ascii_text or "image"


def output_filename(src_name: str, keep_names: bool) -> str:
    path = Path(src_name)
    ext = path.suffix.lower()
    if ext in {".jpg", ".jpeg", ".heic", ".heif", ".bmp", ".tif", ".tiff"}:
        target_ext = ".jpg"
    elif ext == ".png":
        target_ext = ".png"
    elif ext == ".webp":
        target_ext = ".webp"
    else:
        target_ext = ".jpg"

    if keep_names:
        stem = path.stem.strip()
        if not stem:
            stem = "image"
        return f"{stem}{target_ext}"

    return f"{sanitize_stem(path.stem)}{target_ext}"


def iter_sources(inputs: Iterable[str]) -> Iterable[Tuple[str, Path, bool]]:
    """Yield (display_name, file_path, is_temp) for each supported image."""
    for raw in inputs:
        p = Path(raw)
        if not p.exists():
            print(f"WAARSCHUWING: pad bestaat niet: {raw}", file=sys.stderr)
            continue

        if p.is_file() and p.suffix.lower() == ".zip":
            with zipfile.ZipFile(p, "r") as zf:
                for info in sorted(zf.infolist(), key=lambda i: i.filename):
                    if info.is_dir():
                        continue
                    parts = Path(info.filename).parts
                    if "__MACOSX" in parts:
                        continue
                    base = Path(info.filename).name
                    if not base or base.startswith("."):
                        continue
                    if Path(base).suffix.lower() not in SUPPORTED_EXTS:
                        continue
                    tmp = tempfile.NamedTemporaryFile(
                        prefix="vd_img_",
                        suffix=Path(base).suffix.lower(),
                        delete=False,
                    )
                    try:
                        with zf.open(info, "r") as src:
                            shutil.copyfileobj(src, tmp)
                    finally:
                        tmp.close()
                    yield (f"{p.name}:{info.filename}", Path(tmp.name), True)
        elif p.is_file():
            if p.suffix.lower() in SUPPORTED_EXTS:
                yield (p.name, p, False)
            else:
                print(
                    f"OVERGESLAGEN (niet-ondersteund formaat): {raw}",
                    file=sys.stderr,
                )
        elif p.is_dir():
            for child in sorted(p.rglob("*")):
                if not child.is_file():
                    continue
                if any(part.startswith(".") or part == "__MACOSX" for part in child.parts):
                    continue
                if child.suffix.lower() in SUPPORTED_EXTS:
                    yield (child.name, child, False)


def get_size_with_identify(path: Path) -> Optional[Tuple[int, int]]:
    tool = find_identify()
    if not tool:
        return None
    if tool == "magick":
        cmd = ["magick", "identify", "-format", "%w %h", f"{path}[0]"]
    else:
        cmd = ["identify", "-format", "%w %h", f"{path}[0]"]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        w, h = res.stdout.strip().split()
        return (int(w), int(h))
    except Exception:
        return None


def get_image_dimensions(path: Path) -> Optional[Tuple[int, int]]:
    if HAS_PIL:
        try:
            with Image.open(path) as img:
                transposed = ImageOps.exif_transpose(img)
                return transposed.size
        except Exception:
            pass
    return get_size_with_identify(path)


def process_with_pil(
    src_path: Path, dst_path: Path, max_size: int, quality: int
) -> Tuple[Tuple[int, int], Tuple[int, int]]:
    with Image.open(src_path) as raw_img:
        img = ImageOps.exif_transpose(raw_img)
        old_size = img.size

        if max(img.size) > max_size:
            img.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
        new_size = img.size

        ext = dst_path.suffix.lower()
        if ext == ".jpg":
            if img.mode in ("RGBA", "LA") or (
                img.mode == "P" and "transparency" in img.info
            ):
                bg = Image.new("RGB", img.size, (255, 255, 255))
                alpha = img.convert("RGBA")
                bg.paste(alpha, mask=alpha.split()[-1])
                img = bg
            elif img.mode != "RGB":
                img = img.convert("RGB")
            img.save(
                dst_path,
                format="JPEG",
                quality=quality,
                optimize=True,
                progressive=True,
            )
        elif ext == ".png":
            # Save without metadata/exif by recreating pixel data cleanly if needed
            if img.mode not in ("RGB", "RGBA", "L", "LA", "P"):
                img = img.convert("RGBA")
            buf = io.BytesIO()
            img.save(buf, format="PNG", optimize=True)
            dst_path.write_bytes(buf.getvalue())
        elif ext == ".webp":
            if img.mode not in ("RGB", "RGBA"):
                img = img.convert("RGBA" if "A" in img.mode else "RGB")
            img.save(dst_path, format="WEBP", quality=quality, method=6)
        else:
            img.convert("RGB").save(
                dst_path,
                format="JPEG",
                quality=quality,
                optimize=True,
                progressive=True,
            )

        return old_size, new_size


def process_with_imagemagick(
    src_path: Path, dst_path: Path, max_size: int, quality: int
) -> Tuple[Optional[Tuple[int, int]], Optional[Tuple[int, int]]]:
    tool = find_imagemagick()
    if not tool:
        raise RuntimeError(
            "Noch Pillow (python3-pil) noch ImageMagick (magick/convert) is beschikbaar."
        )
    old_size = get_size_with_identify(src_path)
    cmd = [
        tool,
        str(src_path),
        "-auto-orient",
        "-strip",
        "-resize",
        f"{max_size}x{max_size}>",
    ]
    if dst_path.suffix.lower() in (".jpg", ".webp"):
        cmd.extend(["-quality", str(quality)])
    cmd.append(str(dst_path))
    subprocess.run(cmd, check=True)
    new_size = get_size_with_identify(dst_path)
    return old_size, new_size


def unique_dst_path(out_dir: Path, filename: str, used: set[Path]) -> Path:
    candidate = out_dir / filename
    if candidate not in used:
        used.add(candidate)
        return candidate
    stem = candidate.stem
    ext = candidate.suffix
    idx = 2
    while True:
        alt = out_dir / f"{stem}-{idx}{ext}"
        if alt not in used:
            used.add(alt)
            return alt
        idx += 1


def fmt_dims(dims: Optional[Tuple[int, int]]) -> str:
    if not dims:
        return "?x?"
    return f"{dims[0]}x{dims[1]}"


def run_prepare(args: argparse.Namespace) -> int:
    if not args.out:
        print("FOUT: --out <doelmap> is verplicht.", file=sys.stderr)
        return 2

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    sources = list(iter_sources(args.inputs))
    if not sources:
        print("Geen ondersteunde afbeeldingen gevonden.")
        return 1

    used_targets: set[Path] = set()
    warnings = 0
    errors = 0

    for display_name, src_path, is_temp in sources:
        try:
            orig_base = display_name.split(":", 1)[-1]
            fname = output_filename(orig_base, args.keep_names)
            dst_path = unique_dst_path(out_dir, fname, used_targets)
            old_kb = src_path.stat().st_size / 1024.0

            old_dims: Optional[Tuple[int, int]]
            new_dims: Optional[Tuple[int, int]]
            engine = "PIL"

            if HAS_PIL and src_path.suffix.lower() not in {".heic", ".heif"}:
                try:
                    old_dims, new_dims = process_with_pil(
                        src_path, dst_path, args.max_size, args.quality
                    )
                except Exception:
                    engine = "ImageMagick"
                    old_dims, new_dims = process_with_imagemagick(
                        src_path, dst_path, args.max_size, args.quality
                    )
            else:
                engine = "ImageMagick"
                old_dims, new_dims = process_with_imagemagick(
                    src_path, dst_path, args.max_size, args.quality
                )

            new_kb = dst_path.stat().st_size / 1024.0
            print(
                f"[{engine}] {display_name} -> {dst_path} | "
                f"{fmt_dims(old_dims)} ({old_kb:.0f} KB) -> "
                f"{fmt_dims(new_dims)} ({new_kb:.0f} KB)"
            )
            if new_kb > 1024:
                warnings += 1
                print(
                    f"  WAARSCHUWING: {dst_path} is nog steeds {new_kb:.0f} KB (> 1024 KB)."
                )
        except Exception as exc:
            errors += 1
            print(f"FOUT bij verwerken van {display_name}: {exc}", file=sys.stderr)
        finally:
            if is_temp and src_path.exists():
                try:
                    src_path.unlink()
                except OSError:
                    pass

    print(
        f"Klaar: {len(sources) - errors} verwerkt, {warnings} waarschuwing(en), {errors} fout(en)."
    )
    return 1 if errors else 0


def run_check(args: argparse.Namespace) -> int:
    paths: List[Path] = []
    for raw in args.inputs:
        p = Path(raw)
        if not p.exists():
            print(f"WAARSCHUWING: pad bestaat niet: {raw}", file=sys.stderr)
            continue
        if p.is_file():
            if p.suffix.lower() in SUPPORTED_EXTS:
                paths.append(p)
        elif p.is_dir():
            for child in sorted(p.rglob("*")):
                if child.is_file() and child.suffix.lower() in SUPPORTED_EXTS:
                    paths.append(child)

    if not paths:
        print("OK: geen afbeeldingen om te controleren.")
        return 0

    oversized = 0
    unreadable = 0
    size_warnings = 0

    for p in paths:
        kb = p.stat().st_size / 1024.0
        dims = get_image_dimensions(p)
        if not dims:
            unreadable += 1
            print(f"FOUT: kan afmetingen niet lezen: {p}", file=sys.stderr)
            continue
        w, h = dims
        if max(w, h) > args.max_size:
            oversized += 1
            print(
                f"TE GROOT: {p} ({w}x{h}, {kb:.0f} KB) overschrijdt max. {args.max_size}px"
            )
        elif kb > args.max_kb:
            size_warnings += 1
            print(
                f"WAARSCHUWING: {p} ({w}x{h}, {kb:.0f} KB) is zwaarder dan {args.max_kb} KB"
            )

    if oversized or unreadable:
        print(
            f"Controle MISLUKT: {oversized} te groot, {unreadable} onleesbaar, "
            f"{size_warnings} waarschuwing(en) (op {len(paths)} beeld(en))."
        )
        return 1

    print(
        f"OK: alle {len(paths)} gecontroleerde beeld(en) zijn max. {args.max_size}px "
        f"({size_warnings} waarschuwing(en) over bestandsgrootte)."
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Bereid foto's voor of controleer afmetingen voor www.veldenduin.be."
    )
    parser.add_argument(
        "inputs",
        nargs="+",
        help="Bronbestand(en), map(pen) of .zip-archief met afbeeldingen.",
    )
    parser.add_argument(
        "--out",
        help="Doelmap voor verwerkte beelden (verplicht tenzij --check).",
    )
    parser.add_argument(
        "--max-size",
        type=int,
        default=1920,
        help="Maximale breedte of hoogte in pixels (standaard: 1920).",
    )
    parser.add_argument(
        "--quality",
        type=int,
        default=85,
        help="JPG/WebP-kwaliteit (standaard: 85).",
    )
    parser.add_argument(
        "--keep-names",
        action="store_true",
        help="Behoud originele bestandsnamen in plaats van opschonen naar kleine letters.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Controleer alleen of beelden <= --max-size px en <= --max-kb KB zijn.",
    )
    parser.add_argument(
        "--max-kb",
        type=int,
        default=1500,
        help="Waarschuwingsgrens in KB voor --check (standaard: 1500).",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    if args.check:
        return run_check(args)
    return run_prepare(args)


if __name__ == "__main__":
    raise SystemExit(main())
