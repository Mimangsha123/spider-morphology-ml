"""Copy the web app into the Android project's assets.

The APK ships the same files GitHub Pages serves - `docs/index.html`, the two JSON files
it fetches and the picture guides in `docs/guide/` - so the app is the web app, offline. Anything else in `docs/` (the Pages marker,
the mapping write-up) has no business in the APK.

Run it after `build_key.py` or `build_ml_models.py` change the data, or via `make android-assets`.

Usage:
    python src/sync_android_assets.py [--check]

`--check` only reports whether the copies are current, and exits non-zero if they are not.
"""
from __future__ import annotations

import argparse
import filecmp
import shutil
import sys

from prepare_data import ROOT

DOCS = ROOT / "docs"
ASSETS = ROOT / "android" / "app" / "src" / "main" / "assets"
FILES = ("index.html", "key-data.json", "ml-models.json")
GUIDE_DIR = "guide"


def all_files() -> list[str]:
    """FILES plus every picture guide, as paths relative to docs/."""
    guides = sorted(p.relative_to(DOCS).as_posix() for p in (DOCS / GUIDE_DIR).glob("*")
                    if p.is_file()) if (DOCS / GUIDE_DIR).is_dir() else []
    return list(FILES) + guides


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true",
                    help="report instead of copying; exit 1 if the assets are stale")
    args = ap.parse_args()

    missing = [f for f in FILES if not (DOCS / f).exists()]
    if missing:
        print(f"ERROR: {', '.join(missing)} missing from {DOCS}. "
              f"Run: python src/build_key.py && python src/build_ml_models.py")
        return 1

    files = all_files()
    stale = [f for f in files
             if not (ASSETS / f).exists() or not filecmp.cmp(DOCS / f, ASSETS / f, shallow=False)]

    if args.check:
        if stale:
            print(f"stale in {ASSETS}: {', '.join(stale)}")
            return 1
        print(f"{ASSETS} is current ({len(files)} files)")
        return 0

    ASSETS.mkdir(parents=True, exist_ok=True)
    # Drop guide pictures that no longer exist in docs/.
    if (ASSETS / GUIDE_DIR).is_dir():
        for p in (ASSETS / GUIDE_DIR).glob("*"):
            if p.relative_to(ASSETS).as_posix() not in files:
                p.unlink()
    (ASSETS / GUIDE_DIR).mkdir(exist_ok=True)
    total = 0
    for f in files:
        shutil.copy2(DOCS / f, ASSETS / f)
        total += (ASSETS / f).stat().st_size
    print(f"copied {len(files)} files ({total / 1024:.0f} KB) -> {ASSETS}"
          + (f"; updated: {', '.join(stale)}" if stale else "; already current"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
