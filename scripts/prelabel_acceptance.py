"""Measure pre-label acceptance (accept/edit/delete/missed + ID switches) across tracks."""

from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path

from cvat_xml import ShapeObs, parse_cvat_xml, shape_similarity


def _track_frame_similarity(
    pre_obs: list[ShapeObs],
    post_obs: list[ShapeObs],
    iou_thresh: float,
    poly_thresh: float,
) -> tuple[float, float | None, int, bool]:
    """Compare one pre-label track with one reviewed track over overlapping frames."""
    by_f_pre = {s.frame: s for s in pre_obs}
    by_f_post = {s.frame: s for s in post_obs}
    common = sorted(set(by_f_pre) & set(by_f_post))
    if not common:
        return 0.0, None, 0, False

    scores: list[float] = []
    devs: list[float] = []
    attrs_exact = True
    for f in common:
        sp = by_f_pre[f]
        sq = by_f_post[f]
        score, dev = shape_similarity(sp, sq, poly_thresh=poly_thresh)
        if sp.shape_type == "polyline":
            if dev is None or dev > poly_thresh:
                continue
            devs.append(dev)
            scores.append(score)
        else:
            if score < iou_thresh:
                continue
            scores.append(score)
        if sp.attributes != sq.attributes:
            attrs_exact = False

    if not scores:
        return 0.0, None, 0, False
    mean_score = sum(scores) / len(scores)
    mean_dev = (sum(devs) / len(devs)) if devs else None
    return mean_score, mean_dev, len(scores), attrs_exact


def evaluate_prelabel(
    pre_path: Path,
    post_path: Path,
    max_tracks: int = 10,
    iou_thresh: float = 0.5,
    edit_iou: float = 0.90,
    poly_thresh: float = 25.0,
    edit_poly: float = 5.0,
) -> str:
    """Evaluate pre-label tracks against reviewed tracks and return Markdown report."""
    pre_tracks = parse_cvat_xml(pre_path)
    post_tracks = parse_cvat_xml(post_path)

    selected_pre_ids = sorted(pre_tracks)[:max_tracks] if max_tracks > 0 else sorted(pre_tracks)
    matched_post_to_pre: dict[int, list[int]] = defaultdict(list)

    rows: list[tuple[int, str, str, str]] = []
    counts = {"accept": 0, "edit": 0, "delete": 0}

    for tid in selected_pre_ids:
        obs_pre = pre_tracks[tid]
        label = obs_pre[0].label if obs_pre else "unknown"
        shape_type = obs_pre[0].shape_type if obs_pre else "box"

        best_post_id: int | None = None
        best_frames = 0
        best_score = 0.0
        best_dev: float | None = None
        best_attrs_exact = False

        for pid, obs_post in post_tracks.items():
            score, dev, n_match, attrs_exact = _track_frame_similarity(
                obs_pre, obs_post, iou_thresh=iou_thresh, poly_thresh=poly_thresh
            )
            if (n_match, score) > (best_frames, best_score):
                best_frames = n_match
                best_score = score
                best_dev = dev
                best_post_id = pid
                best_attrs_exact = attrs_exact

        if best_post_id is None or best_frames == 0:
            decision = "delete"
            note = "khong khop track nao sau review"
        else:
            matched_post_to_pre[best_post_id].append(tid)
            obs_post = post_tracks[best_post_id]
            frame_coverage = best_frames / max(len(obs_pre), len(obs_post))
            if shape_type == "polyline":
                geom_clean = best_dev is not None and best_dev <= edit_poly
                metric_note = f"dev={best_dev:.1f}px" if best_dev is not None else "dev=N/A"
            else:
                geom_clean = best_score >= edit_iou
                metric_note = f"IoU={best_score:.2f}"

            if geom_clean and best_attrs_exact and frame_coverage >= 0.85:
                decision = "accept"
                note = f"khop post #{best_post_id} ({metric_note}, cov={frame_coverage:.0%})"
            else:
                decision = "edit"
                note = f"sua post #{best_post_id} ({metric_note}, attr_ok={best_attrs_exact}, cov={frame_coverage:.0%})"

        counts[decision] += 1
        rows.append((tid, label, decision, note))

    # Detect missed tracks (post tracks not matched by ANY pre track)
    all_matched_post: set[int] = set(matched_post_to_pre)
    if max_tracks > 0 and len(pre_tracks) > max_tracks:
        for tid, obs_pre in pre_tracks.items():
            if tid in selected_pre_ids:
                continue
            for pid, obs_post in post_tracks.items():
                score, _dev, n_match, _ = _track_frame_similarity(
                    obs_pre, obs_post, iou_thresh=iou_thresh, poly_thresh=poly_thresh
                )
                if n_match > 0 and score > 0:
                    all_matched_post.add(pid)

    missed_ids = [pid for pid in sorted(post_tracks) if pid not in all_matched_post]
    id_switches_pre = sum(max(0, len(tids) - 1) for tids in matched_post_to_pre.values())

    total = len(selected_pre_ids)
    lines = [
        f"## Pre-label Acceptance (`{pre_path.name}` -> `{post_path.name}`)",
        "",
        "| Track pre-label | Lop | Quyet dinh | Ghi chu |",
        "|---|---|---|---|",
    ]
    for tid, lbl, dec, note in rows:
        lines.append(f"| #{tid} | `{lbl}` | **{dec}** | {note} |")

    lines.extend(["", "| Chi so | So luong | Ti le (%) |", "|---|---|---|"])
    for key in ("accept", "edit", "delete"):
        pct = (100.0 * counts[key] / total) if total else 0.0
        lines.append(f"| **{key.capitalize()}** | {counts[key]} | {pct:.1f}% |")
    lines.append(f"| **Missed** (model bo sot) | {len(missed_ids)} | — |")
    lines.append(f"| **ID switch truoc sua** | {id_switches_pre} | — |")
    if missed_ids:
        missed_desc = ", ".join(f"#{pid} ({post_tracks[pid][0].label})" for pid in missed_ids[:5])
        lines.append(f"\n**Cac track model bo sot:** {missed_desc}")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate pre-label track acceptance against post-review XML.")
    parser.add_argument("--pre", required=True, type=Path, help="Pre-label CVAT XML path.")
    parser.add_argument("--post", required=True, type=Path, help="Human-reviewed CVAT XML path.")
    parser.add_argument("--max-tracks", type=int, default=10, help="Max pre-label tracks to inspect (0=all).")
    parser.add_argument("--iou-thresh", type=float, default=0.5, help="Min IoU to match track.")
    parser.add_argument("--edit-iou", type=float, default=0.90, help="IoU threshold separating accept vs edit.")
    parser.add_argument("--poly-thresh", type=float, default=25.0, help="Max polyline deviation to match.")
    parser.add_argument("--edit-poly", type=float, default=5.0, help="Polyline deviation (px) for accept.")
    parser.add_argument("--out", type=Path, default=None, help="Optional Markdown output path.")
    args = parser.parse_args()

    report = evaluate_prelabel(
        args.pre,
        args.post,
        max_tracks=args.max_tracks,
        iou_thresh=args.iou_thresh,
        edit_iou=args.edit_iou,
        poly_thresh=args.poly_thresh,
        edit_poly=args.edit_poly,
    )
    print(report)
    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(report, encoding="utf-8")


if __name__ == "__main__":
    main()
