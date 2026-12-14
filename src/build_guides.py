"""Convert the question guide pictures into web-sized images for the identification key.

The source pictures are one PNG per question in `Pic web/` (about 86 MB in all), named by
question number: `Q4.png`, `Q14 (3).png`, `Q1_body_length_photo.png` and so on. Each is a
labelled plate showing what the question asks about and, for choice questions, an example of
every option.

For every question that has a picture this writes, under `docs/guide/`:

  q<id>.webp      full view for the enlarged viewer (at most 1800 px wide / 2600 px tall)
  q<id>-sm.webp   inline preview inside the question card (900 px wide)

plus `docs/guide/guides.json` ({"<id>": [width, height]}), which the web app reads to know
which questions have a picture and to reserve its space before it loads.

Where two pictures share a number, PREFER says which one to use. The pictures are numbered
by the earlier 45-question table; `question_for` maps that number onto the current table, which
dropped "How large are the spermathecae?" (old Q27) and moved every later question up by one.

Usage:
    python src/build_guides.py [--src "Pic web"]
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from PIL import Image

from prepare_data import ROOT

SRC_DEFAULT = ROOT / "Pic web"
OUT = ROOT / "docs" / "guide"
FULL_MAX = (1800, 2600)
SMALL_W = 900
QUALITY = 80

# Picture number -> source file to use when several pictures carry the same number.
PREFER = {17: "Q17_all_options.png"}
DROPPED = {27}  # old Q27 "How large are the spermathecae?" is no longer asked


def question_for(picture_no: int) -> int | None:
    """Current question id for a picture numbered by the old table, or None if dropped."""
    if picture_no in DROPPED:
        return None
    return picture_no - 1 if picture_no > 27 else picture_no


def question_id(name: str) -> int | None:
    m = re.match(r"Q(\d+)", name)
    return int(m.group(1)) if m else None


def pick_sources(src: Path) -> dict[int, Path]:
    by_id: dict[int, list[Path]] = {}
    for p in sorted(src.glob("*.png")):
        qid = question_id(p.name)
        if qid is not None:
            by_id.setdefault(qid, []).append(p)
    chosen = {}
    for num, paths in by_id.items():
        qid = question_for(num)
        if qid is None:
            continue
        if len(paths) > 1:
            want = PREFER.get(num)
            match = [p for p in paths if p.name == want]
            if not match:
                raise SystemExit(f"picture {num} has {len(paths)} pictures {[p.name for p in paths]}; "
                                 f"add one to PREFER")
            chosen[qid] = match[0]
        else:
            chosen[qid] = paths[0]
    return chosen


def save_webp(im: Image.Image, path: Path) -> None:
    im.save(path, "WEBP", quality=QUALITY, method=6)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", type=Path, default=SRC_DEFAULT)
    args = ap.parse_args()

    sources = pick_sources(args.src)
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("q*.webp"):
        old.unlink()

    manifest, total = {}, 0
    for qid in sorted(sources):
        im = Image.open(sources[qid])
        im = im.convert("RGBA") if im.mode in ("RGBA", "LA", "P") else im.convert("RGB")
        if im.mode == "RGBA":  # flatten onto white: the plates are drawn on white
            bg = Image.new("RGB", im.size, "white")
            bg.paste(im, mask=im.getchannel("A"))
            im = bg

        full = im.copy()
        full.thumbnail(FULL_MAX, Image.LANCZOS)
        save_webp(full, OUT / f"q{qid}.webp")

        small = im.copy()
        if small.width > SMALL_W:
            small = small.resize((SMALL_W, round(small.height * SMALL_W / small.width)), Image.LANCZOS)
        save_webp(small, OUT / f"q{qid}-sm.webp")

        manifest[str(qid)] = [full.width, full.height]
        total += (OUT / f"q{qid}.webp").stat().st_size + (OUT / f"q{qid}-sm.webp").stat().st_size

    (OUT / "guides.json").write_text(json.dumps(manifest, separators=(",", ":")))
    print(f"{len(manifest)} guide pictures ({total / 1e6:.1f} MB) -> {OUT}")


if __name__ == "__main__":
    main()
