"""Compute Inter-Annotator Agreement (IAA) metrics from two CVAT video 1.1 XML files."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

from cvat_xml import (
    cohen_kappa,
    count_flicker_events,
    group_by_frame,
    match_frame_shapes,
    parse_cvat_xml,
)


@dataclass
class IAAResult:
    """Structured IAA summary for reuse in gold_compare.py and CLI output."""

    per_class: dict[str, dict[str, float | int]]
    overall_tp: int
    overall_a: int
    overall_b: int
    overall_precision: float
    overall_recall: float
    overall_f1: float
    polyline_mean_px: float | None
    attr_kappas: dict[str, tuple[float | None, int]]
    overall_kappa: float | None
    id_switches: int
    flicker_a: tuple[int, int, int]
    flicker_b: tuple[int, int, int]


def compute_iaa(
    xml_a: Path,
    xml_b: Path,
    iou_thresh: float = 0.5,
    poly_thresh: float = 25.0,
    step: int = 1,
) -> IAAResult:
    """Compute F1, polyline deviation, Cohen's kappa, ID switch, and flicker rate."""
    tracks_a = parse_cvat_xml(xml_a)
    tracks_b = parse_cvat_xml(xml_b)
    frames_a = group_by_frame(tracks_a, step=step)
    frames_b = group_by_frame(tracks_b, step=step)
    all_frames = sorted(set(frames_a) | set(frames_b))

    tp_cls: dict[str, int] = defaultdict(int)
    cnt_a: dict[str, int] = defaultdict(int)
    cnt_b: dict[str, int] = defaultdict(int)
    poly_devs: list[float] = []
    attr_pairs: dict[str, tuple[list[str], list[str]]] = defaultdict(lambda: ([], []))
    all_y1: list[str] = []
    all_y2: list[str] = []

    last_partner_for_a: dict[int, int] = {}
    id_switches = 0

    for f in all_frames:
        la = frames_a.get(f, [])
        lb = frames_b.get(f, [])
        for s in la:
            cnt_a[s.label] += 1
        for s in lb:
            cnt_b[s.label] += 1

        matches = match_frame_shapes(la, lb, iou_thresh=iou_thresh, poly_thresh=poly_thresh)
        for sa, sb, _score, dev in matches:
            tp_cls[sa.label] += 1
            if dev is not None:
                poly_devs.append(dev)
            for attr_name in sorted(set(sa.attributes) & set(sb.attributes)):
                va = sa.attributes[attr_name]
                vb = sb.attributes[attr_name]
                key = f"{sa.label}.{attr_name}"
                attr_pairs[key][0].append(va)
                attr_pairs[key][1].append(vb)
                all_y1.append(va)
                all_y2.append(vb)

            prev_b = last_partner_for_a.get(sa.track_id)
            if prev_b is not None and prev_b != sb.track_id:
                id_switches += 1
            last_partner_for_a[sa.track_id] = sb.track_id

    per_class: dict[str, dict[str, float | int]] = {}
    for cls in sorted(set(cnt_a) | set(cnt_b)):
        tp = tp_cls[cls]
        na = cnt_a[cls]
        nb = cnt_b[cls]
        p = tp / nb if nb else 0.0
        r = tp / na if na else 0.0
        f1 = (2 * p * r / (p + r)) if (p + r) > 0 else 0.0
        per_class[cls] = {"tp": tp, "a": na, "b": nb, "precision": p, "recall": r, "f1": f1}

    tot_tp = sum(tp_cls.values())
    tot_a = sum(cnt_a.values())
    tot_b = sum(cnt_b.values())
    tot_p = tot_tp / tot_b if tot_b else 0.0
    tot_r = tot_tp / tot_a if tot_a else 0.0
    tot_f1 = (2 * tot_p * tot_r / (tot_p + tot_r)) if (tot_p + tot_r) > 0 else 0.0

    attr_kappas = {
        key: (cohen_kappa(ys[0], ys[1]), len(ys[0])) for key, ys in sorted(attr_pairs.items())
    }
    overall_kappa = cohen_kappa(all_y1, all_y2)
    poly_mean = (sum(poly_devs) / len(poly_devs)) if poly_devs else None

    return IAAResult(
        per_class=per_class,
        overall_tp=tot_tp,
        overall_a=tot_a,
        overall_b=tot_b,
        overall_precision=tot_p,
        overall_recall=tot_r,
        overall_f1=tot_f1,
        polyline_mean_px=poly_mean,
        attr_kappas=attr_kappas,
        overall_kappa=overall_kappa,
        id_switches=id_switches,
        flicker_a=count_flicker_events(tracks_a),
        flicker_b=count_flicker_events(tracks_b),
    )


def format_iaa_markdown(res: IAAResult, name_a: str, name_b: str) -> str:
    """Format IAA result as Markdown ready to paste into iaa_report.md."""
    lines = [
        f"## Ket qua IAA: `{name_a}` vs `{name_b}`",
        "",
        "| Chi so | Gia tri | Nguong tham chieu |",
        "|---|---|---|",
        f"| **F1 tong the** | `{res.overall_f1:.3f}` (P={res.overall_precision:.3f}, R={res.overall_recall:.3f}, TP={res.overall_tp}/{res.overall_a},{res.overall_b}) | >= 0.85 tot |",
    ]
    for cls, stats in res.per_class.items():
        lines.append(
            f"| — F1 `{cls}` | `{stats['f1']:.3f}` (P={stats['precision']:.3f}, R={stats['recall']:.3f}) | — |"
        )
    poly_str = f"`{res.polyline_mean_px:.2f} px`" if res.polyline_mean_px is not None else "N/A"
    lines.append(f"| **Do lech polyline (px)** | {poly_str} | <= 5.0 px |")
    kappa_str = f"`{res.overall_kappa:.3f}`" if res.overall_kappa is not None else "N/A"
    lines.append(f"| **Cohen's kappa thuoc tinh (tong)** | {kappa_str} | >= 0.80 tot; < 0.60 sua luat |")
    for attr_key, (kv, n_obs) in res.attr_kappas.items():
        k_s = f"`{kv:.3f}` (n={n_obs})" if kv is not None else f"N/A (n={n_obs})"
        lines.append(f"| — kappa `{attr_key}` | {k_s} | — |")
    lines.append(f"| **ID switch (doi cap giua 2 nguoi)** | `{res.id_switches}` | Cang thap cang tot |")
    fa, ta, sa = res.flicker_a
    fb, tb, sb = res.flicker_b
    ra = (fa / sa) if sa else 0.0
    rb = (fb / sb) if sb else 0.0
    lines.append(
        f"| **Flicker (dao chieu thuoc tinh)** | A: `{fa}` ({ra:.3f}/buoc, raw={ta}) · B: `{fb}` ({rb:.3f}/buoc, raw={tb}) | Muc tieu = 0 |"
    )

    low_items: list[tuple[float, str]] = []
    for cls, stats in res.per_class.items():
        low_items.append((float(stats["f1"]), f"F1 lop `{cls}` = {stats['f1']:.3f}"))
    for attr_key, (kv, _) in res.attr_kappas.items():
        if kv is not None:
            low_items.append((kv, f"kappa `{attr_key}` = {kv:.3f}"))
    low_items.sort(key=lambda x: x[0])

    lines.extend(["", "### Top 3 diem dong thuan thap nhat"])
    for idx, (_score, desc) in enumerate(low_items[:3], start=1):
        lines.append(f"{idx}. {desc}")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Compute IAA metrics between two CVAT XML exports.")
    parser.add_argument("--a", required=True, type=Path, help="Annotator A XML path.")
    parser.add_argument("--b", required=True, type=Path, help="Annotator B XML path.")
    parser.add_argument("--iou-thresh", type=float, default=0.5, help="IoU threshold for box/polygon.")
    parser.add_argument(
        "--poly-thresh", type=float, default=25.0, help="Max row deviation (px) to match polylines."
    )
    parser.add_argument("--step", type=int, default=1, help="Sample every N-th frame (default 1).")
    parser.add_argument("--out", type=Path, default=None, help="Optional Markdown output path.")
    args = parser.parse_args()

    res = compute_iaa(
        args.a, args.b, iou_thresh=args.iou_thresh, poly_thresh=args.poly_thresh, step=args.step
    )
    report = format_iaa_markdown(res, args.a.name, args.b.name)
    print(report)
    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(report, encoding="utf-8")


if __name__ == "__main__":
    main()
