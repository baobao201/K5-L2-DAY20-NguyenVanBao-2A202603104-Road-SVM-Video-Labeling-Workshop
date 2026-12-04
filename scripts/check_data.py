"""Validate dataset formatting (QCD-27) and sources.csv provenance/license (QCD-25)."""

from __future__ import annotations

import argparse
import csv
import hashlib
from pathlib import Path

try:
    import cv2  # type: ignore
except ImportError:
    cv2 = None

try:
    from PIL import Image  # type: ignore
except ImportError:
    Image = None


def _image_width(path: Path) -> int | None:
    if cv2 is not None:
        img = cv2.imread(str(path))
        return int(img.shape[1]) if img is not None else None
    if Image is not None:
        try:
            with Image.open(path) as im:
                return int(im.size[0])
        except Exception:
            return None
    return None


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def check_frames(
    frames_dir: Path, expected_clips: int, expected_frames: int, expected_width: int
) -> list[str]:
    """Verify QCD-27: exact clip count, frame count, 1280px width, no duplicate hashes."""
    issues: list[str] = []
    clip_dirs = sorted(p for p in frames_dir.iterdir() if p.is_dir())
    if len(clip_dirs) != expected_clips:
        issues.append(f"QCD-27: tim thay {len(clip_dirs)} thu muc clip (yeu cau {expected_clips})")

    for cdir in clip_dirs:
        jpgs = sorted(cdir.glob("*.jpg"))
        if len(jpgs) != expected_frames:
            issues.append(
                f"QCD-27 [{cdir.name}]: co {len(jpgs)} frame (yeu cau {expected_frames})"
            )
        seen_hashes: dict[str, str] = {}
        for jpg in jpgs:
            w = _image_width(jpg)
            if w is None:
                issues.append(f"QCD-27 [{cdir.name}/{jpg.name}]: khong doc duoc anh")
                continue
            if w != expected_width:
                issues.append(
                    f"QCD-27 [{cdir.name}/{jpg.name}]: rong {w}px (yeu cau {expected_width}px)"
                )
            digest = sha256_file(jpg)
            if digest in seen_hashes:
                issues.append(
                    f"QCD-27 [{cdir.name}]: frame trung nhau ({seen_hashes[digest]} == {jpg.name})"
                )
            else:
                seen_hashes[digest] = jpg.name
    return issues


def check_sources(sources_csv: Path, expected_clips: int) -> list[str]:
    """Verify QCD-25: every clip has valid source_type, url_or_owner, licence_or_consent, scene."""
    if not sources_csv.is_file():
        return [f"QCD-25: thieu file {sources_csv}"]

    issues: list[str] = []
    rows: list[dict[str, str]] = []
    with sources_csv.open("r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    if len(rows) != expected_clips:
        issues.append(f"QCD-25: sources.csv co {len(rows)} dong (yeu cau {expected_clips})")

    for row in rows:
        cid = row.get("clip_id", "?")
        for col in ("source_type", "url_or_owner", "licence_or_consent", "scene", "conditions"):
            val = (row.get(col) or "").strip()
            if not val or "[FILL" in val:
                issues.append(f"QCD-25 [{cid}]: chua dien cot `{col}`")
        lic = (row.get("licence_or_consent") or "").lower()
        if "standard youtube" in lic:
            issues.append(
                f"QCD-25 [{cid}]: Standard YouTube License khong duoc dung theo de moi -> can doi video CC/tu quay"
            )
    return issues


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Check QCD-25 and QCD-27 data requirements.")
    parser.add_argument(
        "--frames-dir", type=Path, default=repo_root / "data" / "frames"
    )
    parser.add_argument(
        "--sources-csv", type=Path, default=repo_root / "submission" / "sources.csv"
    )
    parser.add_argument("--expected-clips", type=int, default=10)
    parser.add_argument("--expected-frames", type=int, default=20)
    parser.add_argument("--expected-width", type=int, default=1280)
    args = parser.parse_args()

    qcd27 = check_frames(
        args.frames_dir, args.expected_clips, args.expected_frames, args.expected_width
    )
    qcd25 = check_sources(args.sources_csv, args.expected_clips)

    print("=== KET QUA KIEM TRA DU LIEU ===")
    print(f"QCD-27 (quy cach anh/frame): {'PASS' if not qcd27 else f'{len(qcd27)} van de'}")
    for msg in qcd27:
        print(f"  - {msg}")

    print(f"QCD-25 (nguon & giay phep):  {'PASS' if not qcd25 else f'{len(qcd25)} van de'}")
    for msg in qcd25:
        print(f"  - {msg}")


if __name__ == "__main__":
    main()
