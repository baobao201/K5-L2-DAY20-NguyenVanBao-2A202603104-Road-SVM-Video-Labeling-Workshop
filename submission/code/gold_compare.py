"""Compare annotators against team-gold XML and evaluate Release / Hold / Rework decision."""

from __future__ import annotations

import argparse
import csv
from datetime import date
from pathlib import Path

from iaa_video import compute_iaa


def f1_to_rubric_score(f1: float) -> float:
    """Linear score from Lab Day 20 rubric: F1 0.50 -> 0, 0.85 -> 13."""
    if f1 <= 0.50:
        return 0.0
    if f1 >= 0.85:
        return 13.0
    return 13.0 * (f1 - 0.50) / (0.85 - 0.50)


def _normalize_severity(val: str) -> str:
    s = val.strip().lower()
    if s in {"nang", "nặng", "severe", "critical"}:
        return "nang"
    if s in {"chinh", "chính", "major"}:
        return "chinh"
    if s in {"nhe", "nhẹ", "minor"}:
        return "nhe"
    return "none"


def evaluate_qc_csv(qc_csv: Path) -> tuple[int, int, int, int]:
    """Return (total_label_checked, severe_count, major_count, minor_count) from qc2_sheet.csv.

    Dataset-level QCD rows (qc_code starting with 'QCD-') contribute to severe/major/minor
    counts when failed, without inflating the >= 60 label sample count.
    """
    total = 0
    severe = 0
    major = 0
    minor = 0
    with qc_csv.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            note = (row.get("note") or "").strip()
            if "[FILL" in note:
                continue
            qc_code = (row.get("qc_code") or "").strip().upper()
            if not qc_code.startswith("QCD-"):
                total += 1
            sev = _normalize_severity(row.get("severity") or "")
            if sev == "nang":
                severe += 1
            elif sev == "chinh":
                major += 1
            elif sev == "nhe":
                minor += 1
    return total, severe, major, minor


def count_pending_edge_cases(edge_cases_csv: Path | None) -> int:
    """Count unresolved Type B/C edge cases still marked Pending."""
    if edge_cases_csv is None or not edge_cases_csv.is_file():
        return 0
    pending = 0
    with edge_cases_csv.open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            ttype = (row.get("triage_type") or "").strip().upper()
            status = (row.get("status") or "").strip().lower()
            desc = (row.get("description") or "").strip()
            if "[FILL" in desc:
                continue
            if ttype in {"B", "C"} and status in {"pending", "need info", "open"}:
                pending += 1
    return pending


def decide_lot(total: int, severe: int, major: int, pending_cases: int) -> tuple[str, str]:
    """Apply exact Lab Day 20 Release / Hold / Rework decision rules."""
    if total < 60:
        return "Kiem them (Hold)", f"mau moi kiem {total} nhan (< 60 nhan bat buoc)"
    major_pct = (100.0 * major / total) if total else 0.0
    if severe >= 1:
        return "Rework", f"co {severe} loi nang (>= 1)"
    if major_pct > 5.0:
        return "Rework", f"ti le loi chinh {major_pct:.2f}% (> 5%)"
    if pending_cases > 0:
        return "Hold", f"con {pending_cases} ca mo ho (B/C) chua duoc duyet"
    return "Release", f"dat nguong ({total} nhan, 0 loi nang, loi chinh {major_pct:.2f}% <= 5%)"


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare annotators vs team-gold and evaluate QA decision.")
    parser.add_argument("--gold", required=True, type=Path, help="team-gold CVAT XML path.")
    parser.add_argument("--preds", required=True, nargs="+", type=Path, help="Annotator XML path(s).")
    parser.add_argument("--qc-csv", type=Path, default=None, help="Optional qc2_sheet.csv path.")
    parser.add_argument("--edge-cases-csv", type=Path, default=None, help="Optional edge_cases.csv path.")
    parser.add_argument("--team", default="Nhom_Day20", help="Team name for decision memo.")
    parser.add_argument("--out-decision", type=Path, default=None, help="Optional output path for 5-line memo.")
    args = parser.parse_args()

    print("| File so sanh vs team-gold | F1 | Diem F1 (/13) | Polyline (px) | Kappa | ID switch |")
    print("|---|---|---|---|---|---|")
    mean_f1s: list[float] = []
    mean_kappas: list[float] = []
    tot_switches: list[int] = []

    for pred in args.preds:
        res = compute_iaa(args.gold, pred)
        score = f1_to_rubric_score(res.overall_f1)
        poly_s = f"{res.polyline_mean_px:.2f}" if res.polyline_mean_px is not None else "N/A"
        kappa_s = f"{res.overall_kappa:.3f}" if res.overall_kappa is not None else "N/A"
        print(
            f"| `{pred.name}` | `{res.overall_f1:.3f}` | `{score:.1f}` | {poly_s} | {kappa_s} | {res.id_switches} |"
        )
        mean_f1s.append(res.overall_f1)
        if res.overall_kappa is not None:
            mean_kappas.append(res.overall_kappa)
        tot_switches.append(res.id_switches)

    if args.qc_csv is not None:
        total, severe, major, minor = evaluate_qc_csv(args.qc_csv)
        pending = count_pending_edge_cases(args.edge_cases_csv)
        decision, reason = decide_lot(total, severe, major, pending)
        major_pct = (100.0 * major / total) if total else 0.0
        avg_f1 = sum(mean_f1s) / len(mean_f1s) if mean_f1s else 0.0
        avg_k = f"{sum(mean_kappas) / len(mean_kappas):.3f}" if mean_kappas else "N/A"
        avg_sw = sum(tot_switches) / len(tot_switches) if tot_switches else 0.0

        memo = "\n".join(
            [
                f"Nhóm: {args.team}   Guideline: v1   Ngày: {date.today().isoformat()}",
                f"Mẫu kiểm: {total} nhãn (≥ 60) · lỗi nặng: {severe} · lỗi chính: {major_pct:.2f}% · lỗi nhẹ: {minor}",
                f"Đồng thuận (vs team-gold): F1 {avg_f1:.3f}, kappa {avg_k}, ID switch {avg_sw:.1f}",
                f"Quyết định: {decision} — lý do: {reason}",
                "Rủi ro còn lại: [FILL: ghi ngắn gọn ca biên hoặc lớp còn nhạy cảm]",
            ]
        )
        print("\n--- Memo decision.md ---")
        print(memo)
        if args.out_decision is not None:
            args.out_decision.parent.mkdir(parents=True, exist_ok=True)
            args.out_decision.write_text(memo + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
