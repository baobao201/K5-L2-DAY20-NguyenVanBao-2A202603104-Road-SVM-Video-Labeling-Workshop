"""Package all Lab Day 20 deliverables (including frames/) into drive_upload/."""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path


def build_drive_package(root: Path, out_dir: Path) -> None:
    submission_dir = root / "submission"
    frames_dir = root / "data" / "frames"

    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # Copy official submission deliverables (excluding raw prelabels/ backup folder if present)
    for item in submission_dir.iterdir():
        if item.name == "prelabels":
            continue
        dest = out_dir / item.name
        if item.is_dir():
            shutil.copytree(item, dest)
        else:
            shutil.copy2(item, dest)

    # Include extracted frames/ (10 clips x 20 frames = 200 JPGs) for private class Drive
    if frames_dir.is_dir():
        shutil.copytree(frames_dir, out_dir / "frames")

    checks = [
        ("1. sources.csv, contact_sheet.jpg, frames/", (out_dir / "sources.csv").is_file() and (out_dir / "contact_sheet.jpg").is_file() and (out_dir / "frames").is_dir()),
        ("2. guideline_v0.pdf, guideline_v1.pdf, changelog.md", (out_dir / "guideline_v0.pdf").is_file() and (out_dir / "guideline_v1.pdf").is_file() and (out_dir / "changelog.md").is_file()),
        ("3. cvat_export/", (out_dir / "cvat_export").is_dir()),
        ("4. iaa_report.md", (out_dir / "iaa_report.md").is_file()),
        ("5. prelabel_report.md", (out_dir / "prelabel_report.md").is_file()),
        ("6. edge_cases.csv + cr_forms.md", (out_dir / "edge_cases.csv").is_file() and (out_dir / "cr_forms.md").is_file()),
        ("7. qc2_sheet.csv + decision.md", (out_dir / "qc2_sheet.csv").is_file() and (out_dir / "decision.md").is_file()),
        ("8. present.pdf", (out_dir / "present.pdf").is_file()),
        ("9. code/", (out_dir / "code").is_dir()),
    ]
    jpg_count = len(list((out_dir / "frames").rglob("*.jpg"))) if (out_dir / "frames").is_dir() else 0
    xml_count = len(list((out_dir / "cvat_export").glob("*.xml"))) if (out_dir / "cvat_export").is_dir() else 0
    py_count = len(list((out_dir / "code").glob("*.py"))) if (out_dir / "code").is_dir() else 0

    print(f"Drive package built at: {out_dir}")
    print(f"  frames JPGs: {jpg_count} | cvat_export XMLs: {xml_count} | code PYs: {py_count}")
    for label, ok in checks:
        print(f"  [{'OK' if ok else 'MISSING'}] {label}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build complete Google Drive upload folder for Lab Day 20.")
    parser.add_argument("--root", type=Path, default=Path(r"E:\VinUni\Labs\Day20"))
    parser.add_argument("--out", type=Path, default=Path(r"E:\VinUni\Labs\Day20\drive_upload"))
    args = parser.parse_args()
    build_drive_package(args.root, args.out)


if __name__ == "__main__":
    main()
