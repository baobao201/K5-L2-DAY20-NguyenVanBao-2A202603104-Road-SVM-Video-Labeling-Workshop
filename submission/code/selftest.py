"""Synthetic end-to-end self-test for iaa_video, prelabel_acceptance, check_tracks, and gold_compare."""

from __future__ import annotations

import csv
import subprocess
import sys
import tempfile
from pathlib import Path

from cvat_xml import count_flicker_events, parse_cvat_xml


def _write_xml(path: Path, tracks_xml: str) -> None:
    content = f'<?xml version="1.0" encoding="utf-8"?>\n<annotations>\n  <version>1.1</version>\n{tracks_xml}\n</annotations>\n'
    path.write_text(content, encoding="utf-8")


def _box(frame: int, xtl: float, ytl: float, xbr: float, ybr: float, occluded: int = 0, attr: tuple[str, str] | None = None) -> str:
    attr_xml = f'<attribute name="{attr[0]}">{attr[1]}</attribute>' if attr else ""
    return f'    <box frame="{frame}" outside="0" occluded="{occluded}" keyframe="1" xtl="{xtl}" ytl="{ytl}" xbr="{xbr}" ybr="{ybr}">{attr_xml}</box>'


def _poly(tag: str, frame: int, pts: list[tuple[float, float]], occluded: int = 0, attr: tuple[str, str] | None = None) -> str:
    pts_str = ";".join(f"{x},{y}" for x, y in pts)
    attr_xml = f'<attribute name="{attr[0]}">{attr[1]}</attribute>' if attr else ""
    return f'    <{tag} frame="{frame}" outside="0" occluded="{occluded}" keyframe="1" points="{pts_str}">{attr_xml}</{tag}>'


def _write_qc_csv(path: Path, n_rows: int, major: int, severe: int) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["sample_id", "clip_id", "frame", "track_id", "class_name", "qc_code", "severity", "reviewer", "note"],
        )
        writer.writeheader()
        for i in range(n_rows):
            sev = "none"
            code = "PASS"
            if i < severe:
                sev, code = "nang", "QC1-01"
            elif i < severe + major:
                sev, code = "chinh", "QCV-21"
            writer.writerow(
                {
                    "sample_id": f"S{i+1:02d}",
                    "clip_id": "clip_02",
                    "frame": f"f{(i % 20)+1:02d}",
                    "track_id": 1,
                    "class_name": "lane",
                    "qc_code": code,
                    "severity": sev,
                    "reviewer": "Bao",
                    "note": "ok" if sev == "none" else "test finding",
                }
            )


def run_selftest() -> None:
    scripts_dir = Path(__file__).resolve().parent
    py = sys.executable

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        # 8-frame traffic light matching Exit Ticket Q2: red,red,red,green,red,green,green,green -> 2 flickers
        tl_colors_flicker = ["red", "red", "red", "green", "red", "green", "green", "green"]
        tl_colors_clean = ["red", "red", "red", "green", "green", "green", "green", "green"]

        # Annotator A (with flicker + geometry jump + gap without occluded)
        track_a1 = "\n".join(_box(f, 100, 50, 140, 130, attr=("color", tl_colors_flicker[f])) for f in range(8))
        # Lane polyline with jump at f2 (>10px) and gap f3->f5 without occluded
        lane_a = "\n".join(
            [
                _poly("polyline", 0, [(200, 100), (200, 300)], attr=("style", "solid")),
                _poly("polyline", 1, [(201, 100), (201, 300)], attr=("style", "solid")),
                _poly("polyline", 2, [(225, 100), (225, 300)], attr=("style", "solid")),
                _poly("polyline", 3, [(225, 100), (225, 300)], attr=("style", "solid")),
                _poly("polyline", 5, [(226, 100), (226, 300)], attr=("style", "solid")),
            ]
        )
        # Crosswalk polygon
        cw_a = "\n".join(
            _poly("polygon", f, [(100, 400), (300, 400), (300, 460), (100, 460)]) for f in range(4)
        )
        xml_a = tmp_dir / "ann_a.xml"
        _write_xml(
            xml_a,
            f'  <track id="1" label="traffic_light">\n{track_a1}\n  </track>\n'
            f'  <track id="2" label="lane">\n{lane_a}\n  </track>\n'
            f'  <track id="3" label="crosswalk">\n{cw_a}\n  </track>',
        )

        # Verify Exit Ticket Q2 flicker logic directly: 2 flicker events
        parsed_a = parse_cvat_xml(xml_a)
        flickers, raw_tr, _ = count_flicker_events({1: parsed_a[1]})
        assert flickers == 2 and raw_tr == 3, f"Expected 2 flickers / 3 transitions, got {flickers}/{raw_tr}"

        # Annotator B / gold (clean colors, ID switch on crosswalk at frame 2)
        track_b1 = "\n".join(_box(f, 102, 50, 142, 130, attr=("color", tl_colors_clean[f])) for f in range(8))
        lane_b = "\n".join(
            [
                _poly("polyline", 0, [(202, 100), (202, 300)], attr=("style", "solid")),
                _poly("polyline", 1, [(203, 100), (203, 300)], attr=("style", "solid")),
                _poly("polyline", 2, [(227, 100), (227, 300)], attr=("style", "solid")),
                _poly("polyline", 3, [(227, 100), (227, 300)], attr=("style", "solid")),
                _poly("polyline", 5, [(228, 100), (228, 300)], attr=("style", "solid")),
            ]
        )
        cw_b1 = "\n".join(_poly("polygon", f, [(100, 400), (300, 400), (300, 460), (100, 460)]) for f in range(2))
        cw_b2 = "\n".join(_poly("polygon", f, [(100, 400), (300, 400), (300, 460), (100, 460)]) for f in range(2, 4))
        xml_b = tmp_dir / "ann_b.xml"
        _write_xml(
            xml_b,
            f'  <track id="10" label="traffic_light">\n{track_b1}\n  </track>\n'
            f'  <track id="11" label="lane">\n{lane_b}\n  </track>\n'
            f'  <track id="12" label="crosswalk">\n{cw_b1}\n  </track>\n'
            f'  <track id="13" label="crosswalk">\n{cw_b2}\n  </track>',
        )

        # Pre-label XML: 1 accept (tl), 1 delete (bogus sign), missing lane & crosswalk
        pre_bogus = "\n".join(_box(f, 500, 200, 540, 240, attr=("group", "warning")) for f in range(4))
        xml_pre = tmp_dir / "pre.xml"
        _write_xml(
            xml_pre,
            f'  <track id="1" label="traffic_light">\n{track_b1}\n  </track>\n'
            f'  <track id="2" label="traffic_sign">\n{pre_bogus}\n  </track>',
        )

        # 1. Test iaa_video.py
        r_iaa = subprocess.run(
            [py, str(scripts_dir / "iaa_video.py"), "--a", str(xml_a), "--b", str(xml_b)],
            capture_output=True,
            text=True,
            check=True,
        )
        assert "F1 tong the" in r_iaa.stdout and "ID switch" in r_iaa.stdout

        # 2. Test prelabel_acceptance.py
        r_pre = subprocess.run(
            [py, str(scripts_dir / "prelabel_acceptance.py"), "--pre", str(xml_pre), "--post", str(xml_b)],
            capture_output=True,
            text=True,
            check=True,
        )
        assert "**accept**" in r_pre.stdout and "**delete**" in r_pre.stdout and "**Missed**" in r_pre.stdout

        # 3. Test check_tracks.py
        chk_csv = tmp_dir / "auto_qc.csv"
        r_chk = subprocess.run(
            [py, str(scripts_dir / "check_tracks.py"), "--input", str(xml_a), "--out-csv", str(chk_csv)],
            capture_output=True,
            text=True,
            check=True,
        )
        assert "QCV-22: 2" in r_chk.stdout and "QCV-23: 1" in r_chk.stdout and "QCV-24: 1" in r_chk.stdout
        assert chk_csv.is_file()

        # 4. Test gold_compare.py (Release vs Rework)
        qc_pass = tmp_dir / "qc_pass.csv"
        qc_fail = tmp_dir / "qc_fail.csv"
        _write_qc_csv(qc_pass, n_rows=60, major=1, severe=0)
        _write_qc_csv(qc_fail, n_rows=60, major=0, severe=1)

        r_gold_pass = subprocess.run(
            [py, str(scripts_dir / "gold_compare.py"), "--gold", str(xml_b), "--preds", str(xml_a), "--qc-csv", str(qc_pass)],
            capture_output=True,
            text=True,
            check=True,
        )
        assert "Quyết định: Release" in r_gold_pass.stdout

        r_gold_fail = subprocess.run(
            [py, str(scripts_dir / "gold_compare.py"), "--gold", str(xml_b), "--preds", str(xml_a), "--qc-csv", str(qc_fail)],
            capture_output=True,
            text=True,
            check=True,
        )
        assert "Quyết định: Rework" in r_gold_fail.stdout

    print("ALL SELFTESTS PASSED")


if __name__ == "__main__":
    run_selftest()
