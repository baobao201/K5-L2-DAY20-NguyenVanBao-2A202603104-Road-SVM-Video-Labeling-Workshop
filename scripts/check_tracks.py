"""Automatic checks for Lab Day 20 video QC codes (QCV-21 .. QCV-24)."""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from cvat_xml import (
    ShapeObs,
    group_by_frame,
    mean_vertex_displacement,
    parse_cvat_xml,
    shape_similarity,
)

STATIC_ATTRS = {("traffic_sign", "group")}


@dataclass
class QCFinding:
    """Single automated QC finding matching qc2_sheet.csv schema."""

    frame: int
    track_id: int
    class_name: str
    qc_code: str
    severity: str
    note: str


def check_tracks(
    xml_path: Path, jump_px: float = 10.0, poly_thresh: float = 25.0
) -> list[QCFinding]:
    """Run automated QCV-21..24 checks on a CVAT video 1.1 XML file."""
    tracks = parse_cvat_xml(xml_path)
    by_frame = group_by_frame(tracks, step=1)
    findings: list[QCFinding] = []

    # QCV-21a: same-frame duplicates (different tracks of same class overlapping strongly)
    for frame, shapes in by_frame.items():
        n = len(shapes)
        for i in range(n):
            for j in range(i + 1, n):
                sa, sb = shapes[i], shapes[j]
                if sa.label != sb.label or sa.shape_type != sb.shape_type:
                    continue
                score, dev = shape_similarity(sa, sb, poly_thresh=poly_thresh)
                is_dup = (dev <= 5.0) if sa.shape_type == "polyline" and dev is not None else (score >= 0.7)
                if is_dup:
                    findings.append(
                        QCFinding(
                            frame=frame,
                            track_id=sb.track_id,
                            class_name=sa.label,
                            qc_code="QCV-21",
                            severity="chinh",
                            note=f"trung lap track #{sa.track_id} va #{sb.track_id} tren cung frame",
                        )
                    )

    # QCV-21b: handoff ID switch (track ends at t, new track of same class starts at t+1 at same spot)
    track_spans = {tid: (obs[0], obs[-1]) for tid, obs in tracks.items() if obs}
    for tid_a, (_, end_obs) in track_spans.items():
        for tid_b, (start_obs, _) in track_spans.items():
            if tid_a == tid_b or end_obs.label != start_obs.label or end_obs.shape_type != start_obs.shape_type:
                continue
            if 1 <= start_obs.frame - end_obs.frame <= 2:
                score, dev = shape_similarity(end_obs, start_obs, poly_thresh=poly_thresh)
                is_same = (dev <= 12.0) if end_obs.shape_type == "polyline" and dev is not None else (score >= 0.5)
                if is_same:
                    findings.append(
                        QCFinding(
                            frame=start_obs.frame,
                            track_id=tid_b,
                            class_name=start_obs.label,
                            qc_code="QCV-21",
                            severity="chinh",
                            note=f"nghi ID switch tu track #{tid_a} (f{end_obs.frame}) -> #{tid_b} (f{start_obs.frame})",
                        )
                    )

    # Per-track checks: QCV-22 (flicker/static attr), QCV-23 (geometry jump), QCV-24 (gap without occluded)
    for tid, obs_list in sorted(tracks.items()):
        if len(obs_list) < 2:
            continue

        # QCV-22: attribute flicker (A -> B -> A within 2 frames) + static attribute change
        attr_names = sorted({k for o in obs_list for k in o.attributes})
        for attr in attr_names:
            changes: list[int] = []
            for idx in range(1, len(obs_list)):
                prev_v = obs_list[idx - 1].attributes.get(attr, "")
                cur_v = obs_list[idx].attributes.get(attr, "")
                if cur_v != prev_v:
                    if (obs_list[idx].label, attr) in STATIC_ATTRS:
                        findings.append(
                            QCFinding(
                                frame=obs_list[idx].frame,
                                track_id=tid,
                                class_name=obs_list[idx].label,
                                qc_code="QCV-22",
                                severity="chinh",
                                note=f"thuoc tinh tinh '{attr}' doi ({prev_v} -> {cur_v})",
                            )
                        )
                    changes.append(idx)
            for k in range(1, len(changes)):
                p_idx = changes[k - 1]
                c_idx = changes[k]
                if (
                    obs_list[c_idx].frame - obs_list[p_idx].frame <= 2
                    and obs_list[c_idx].attributes.get(attr, "")
                    == obs_list[p_idx - 1].attributes.get(attr, "")
                ):
                    findings.append(
                        QCFinding(
                            frame=obs_list[p_idx].frame,
                            track_id=tid,
                            class_name=obs_list[p_idx].label,
                            qc_code="QCV-22",
                            severity="chinh",
                            note=(
                                f"flicker '{attr}': {obs_list[p_idx - 1].attributes.get(attr, '')} -> "
                                f"{obs_list[p_idx].attributes.get(attr, '')} -> {obs_list[c_idx].attributes.get(attr, '')}"
                            ),
                        )
                    )

        # QCV-23 & QCV-24
        for idx in range(1, len(obs_list)):
            prev_obs = obs_list[idx - 1]
            cur_obs = obs_list[idx]
            gap = cur_obs.frame - prev_obs.frame
            if gap > 1 and not (prev_obs.occluded or cur_obs.occluded):
                findings.append(
                    QCFinding(
                        frame=cur_obs.frame,
                        track_id=tid,
                        class_name=cur_obs.label,
                        qc_code="QCV-24",
                        severity="chinh",
                        note=f"dut quang track f{prev_obs.frame}->f{cur_obs.frame} nhung khong bat occluded",
                    )
                )
            elif gap == 1:
                disp = mean_vertex_displacement(prev_obs, cur_obs)
                if disp > jump_px:
                    findings.append(
                        QCFinding(
                            frame=cur_obs.frame,
                            track_id=tid,
                            class_name=cur_obs.label,
                            qc_code="QCV-23",
                            severity="nhe",
                            note=f"hinh hoc giat {disp:.1f} px (> {jump_px:.1f} px) tu f{prev_obs.frame}",
                        )
                    )

    findings.sort(key=lambda x: (x.frame, x.track_id, x.qc_code))
    return findings


def write_qc_csv(findings: list[QCFinding], out_csv: Path, clip_id: str, reviewer: str) -> None:
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "sample_id",
        "clip_id",
        "frame",
        "track_id",
        "class_name",
        "qc_code",
        "severity",
        "reviewer",
        "note",
    ]
    with out_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for idx, item in enumerate(findings, start=1):
            writer.writerow(
                {
                    "sample_id": f"AUTO-{idx:02d}",
                    "clip_id": clip_id,
                    "frame": f"f{item.frame:02d}",
                    "track_id": item.track_id,
                    "class_name": item.class_name,
                    "qc_code": item.qc_code,
                    "severity": item.severity,
                    "reviewer": reviewer,
                    "note": item.note,
                }
            )


def main() -> None:
    parser = argparse.ArgumentParser(description="Check QCV-21..24 track issues on a CVAT XML file.")
    parser.add_argument("--input", required=True, type=Path, help="CVAT video 1.1 XML path.")
    parser.add_argument("--jump-px", type=float, default=10.0, help="Geometry jump threshold in px (QCV-23).")
    parser.add_argument("--clip-id", default="clip_01", help="Clip ID label for CSV export.")
    parser.add_argument("--reviewer", default="auto", help="Reviewer name for CSV export.")
    parser.add_argument("--out-csv", type=Path, default=None, help="Optional CSV output matching qc2_sheet.csv.")
    args = parser.parse_args()

    findings = check_tracks(args.input, jump_px=args.jump_px)
    counts = Counter(f.qc_code for f in findings)
    print(f"File: {args.input.name} | Tong loi tu dong: {len(findings)}")
    for code in ("QCV-21", "QCV-22", "QCV-23", "QCV-24"):
        print(f"  - {code}: {counts.get(code, 0)}")
    for item in findings:
        print(f"  [f{item.frame:02d} | track #{item.track_id} | {item.class_name}] {item.qc_code} ({item.severity}): {item.note}")

    if args.out_csv is not None:
        write_qc_csv(findings, args.out_csv, clip_id=args.clip_id, reviewer=args.reviewer)
        print(f"Da xuat CSV: {args.out_csv}")


if __name__ == "__main__":
    main()
