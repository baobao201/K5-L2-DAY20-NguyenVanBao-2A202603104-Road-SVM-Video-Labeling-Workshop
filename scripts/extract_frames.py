"""Extract evenly spaced clips, JPEG frames, contact sheets, and sources.csv for Lab Day 20."""

from __future__ import annotations

import argparse
import csv
import subprocess
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np


ROLE_MAP: dict[str, tuple[str, str]] = {
    "clip_01": ("overlap", "Kien + Khanh"),
    "clip_02": ("private", "Kien"),
    "clip_03": ("private", "Kien"),
    "clip_04": ("private", "Kien"),
    "clip_05": ("private", "Khanh"),
    "clip_06": ("private", "Khanh"),
    "clip_07": ("private", "Khanh"),
    "clip_08": ("private", "Diep"),
    "clip_09": ("private", "Bao"),
    "clip_10": ("overlap", "Kien + Khanh"),
}

KNOWN_SOURCES: dict[str, dict[str, str]] = {
    "SbNITwKd7l0.mp4": {
        "source_type": "[FILL: creative_commons / luu_y_license]",
        "url_or_owner": "https://www.youtube.com/watch?v=SbNITwKd7l0 (Raw Hanoi Sounds)",
        "licence_or_consent": "[FILL: Standard YouTube License - can bo sung video CC/tu quay]",
        "recorded_date": "2026-07-11",
        "location": "Cau Giay, Ha Noi",
    }
}


@dataclass
class VideoSpec:
    path: Path
    fps: float
    total_frames: int
    duration: float


@dataclass
class ClipTask:
    clip_id: str
    video: VideoSpec
    start_sec: float


def probe_video(path: Path) -> VideoSpec:
    if not path.is_file():
        raise FileNotFoundError(f"Input video not found: {path}")
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open video: {path}")
    try:
        fps = float(cap.get(cv2.CAP_PROP_FPS) or 0.0)
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        if fps <= 0.0 or total <= 0:
            raise RuntimeError(f"Invalid video metadata for {path}: fps={fps}, frames={total}")
        return VideoSpec(path=path, fps=fps, total_frames=total, duration=total / fps)
    finally:
        cap.release()


def compute_start_times(duration: float, clip_duration: float, num_clips: int) -> list[float]:
    if num_clips <= 0:
        return []
    if num_clips == 1:
        return [max(0.0, min(2.0, 0.5 * (duration - clip_duration)))]

    start_margin = 0.05 * duration
    end_margin = 0.95 * duration - clip_duration
    if end_margin <= start_margin:
        start_margin = 0.0
        end_margin = max(0.0, duration - clip_duration)
    if end_margin <= start_margin:
        return [0.0 for _ in range(num_clips)]

    step = (end_margin - start_margin) / (num_clips - 1)
    return [start_margin + i * step for i in range(num_clips)]


def plan_clips(
    videos: list[VideoSpec], num_clips: int, clip_duration: float
) -> list[ClipTask]:
    """Allocate num_clips across 1 or more source videos."""
    if not videos:
        raise ValueError("At least one input video is required.")

    raw_tasks: list[tuple[VideoSpec, float]] = []
    if len(videos) >= num_clips:
        for spec in videos[:num_clips]:
            start = max(0.0, min(2.0, 0.25 * (spec.duration - clip_duration)))
            raw_tasks.append((spec, start))
    else:
        primary = max(videos, key=lambda v: v.duration)
        secondary = [v for v in videos if v is not primary]
        n_primary = max(1, num_clips - len(secondary))
        for st in compute_start_times(primary.duration, clip_duration, n_primary):
            raw_tasks.append((primary, st))
        for spec in secondary:
            st = max(0.0, min(2.0, 0.5 * (spec.duration - clip_duration)))
            raw_tasks.append((spec, st))

    return [
        ClipTask(clip_id=f"clip_{idx:02d}", video=spec, start_sec=start)
        for idx, (spec, start) in enumerate(raw_tasks[:num_clips], start=1)
    ]


def resize_frame(frame: np.ndarray, target_width: int) -> np.ndarray:
    h, w = frame.shape[:2]
    if target_width <= 0 or w == target_width:
        return frame
    new_h = max(2, (int(round(h * (target_width / w))) // 2) * 2)
    return cv2.resize(frame, (target_width, new_h), interpolation=cv2.INTER_AREA)


def encode_clip_ffmpeg(frames_subdir: Path, clip_path: Path, fps: float) -> None:
    clip_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-framerate",
        f"{fps:g}",
        "-i",
        str(frames_subdir / "frame_%04d.jpg"),
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-crf",
        "20",
        "-an",
        str(clip_path),
    ]
    subprocess.run(cmd, check=True)


def infer_conditions(filename: str) -> str:
    low = filename.lower()
    if any(tok in low for tok in ("dem", "night")):
        return "dem"
    if any(tok in low for tok in ("mua", "rain")):
        return "mua"
    return "ngay"


def fmt_hhmmss(sec: float) -> str:
    total = int(round(max(0.0, sec)))
    h = total // 3600
    m = (total % 3600) // 60
    s = total % 60
    return f"{h:02d}:{m:02d}:{s:02d}"


def build_clip_sheet(frames: list[np.ndarray], out_path: Path) -> None:
    """Save a 5x4 contact sheet (1600x720) for one 20-frame clip."""
    cols, rows = 5, 4
    tw, th = 320, 180
    canvas = np.zeros((rows * th, cols * tw, 3), dtype=np.uint8)
    for idx, img in enumerate(frames[: cols * rows]):
        r, c = divmod(idx, cols)
        thumb = cv2.resize(img, (tw, th), interpolation=cv2.INTER_AREA)
        cv2.putText(
            thumb,
            f"f{idx + 1:02d}",
            (8, 22),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (0, 255, 255),
            1,
            cv2.LINE_AA,
        )
        canvas[r * th : (r + 1) * th, c * tw : (c + 1) * tw] = thumb
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out_path), canvas, [cv2.IMWRITE_JPEG_QUALITY, 92])


def build_master_sheet(
    clip_samples: list[tuple[str, str, str, list[np.ndarray]]], out_path: Path
) -> None:
    """Save overview contact_sheet.jpg: N clips x 4 sampled frames (f01, f07, f14, f20)."""
    if not clip_samples:
        return
    tw, th, bar_h = 320, 180, 26
    row_h = th + bar_h
    cols = 4
    canvas = np.zeros((len(clip_samples) * row_h, cols * tw, 3), dtype=np.uint8)

    for r_idx, (clip_id, src_name, meta_text, frames) in enumerate(clip_samples):
        y0 = r_idx * row_h
        cv2.rectangle(canvas, (0, y0), (cols * tw, y0 + bar_h), (24, 24, 28), -1)
        cv2.putText(
            canvas,
            f"{clip_id} | {src_name} | {meta_text}",
            (10, y0 + 18),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.52,
            (240, 240, 240),
            1,
            cv2.LINE_AA,
        )
        sample_indices = [0, min(6, len(frames) - 1), min(13, len(frames) - 1), len(frames) - 1]
        for c_idx, f_idx in enumerate(sample_indices):
            thumb = cv2.resize(frames[f_idx], (tw, th), interpolation=cv2.INTER_AREA)
            cv2.putText(
                thumb,
                f"f{f_idx + 1:02d}",
                (8, 22),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 255, 255),
                1,
                cv2.LINE_AA,
            )
            canvas[y0 + bar_h : y0 + row_h, c_idx * tw : (c_idx + 1) * tw] = thumb

    out_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out_path), canvas, [cv2.IMWRITE_JPEG_QUALITY, 92])


def extract_all(
    input_paths: list[Path],
    frames_dir: Path,
    clips_dir: Path,
    manifest_path: Path,
    sources_csv_path: Path,
    contact_sheet_path: Path,
    per_clip_sheets_dir: Path,
    num_clips: int,
    frames_per_clip: int,
    target_fps: float,
    width: int,
    jpeg_quality: int,
    skip_clips: bool,
) -> None:
    videos = [probe_video(p) for p in input_paths]
    clip_duration = frames_per_clip / target_fps
    tasks = plan_clips(videos, num_clips=num_clips, clip_duration=clip_duration)

    frames_dir.mkdir(parents=True, exist_ok=True)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    sources_csv_path.parent.mkdir(parents=True, exist_ok=True)

    caps = {v.path: cv2.VideoCapture(str(v.path)) for v in videos}
    manifest_rows: list[dict[str, str | int]] = []
    sources_rows: list[dict[str, str]] = []
    master_samples: list[tuple[str, str, str, list[np.ndarray]]] = []
    encode_params = [cv2.IMWRITE_JPEG_QUALITY, jpeg_quality]

    try:
        for task in tasks:
            clip_id = task.clip_id
            spec = task.video
            cap = caps[spec.path]
            role, assigned_r1 = ROLE_MAP.get(clip_id, ("private", "Unassigned"))
            cond = infer_conditions(spec.path.name)

            clip_frames_dir = frames_dir / clip_id
            clip_frames_dir.mkdir(parents=True, exist_ok=True)
            for old_jpg in clip_frames_dir.glob("*.jpg"):
                old_jpg.unlink()

            target_indices = [
                min(
                    spec.total_frames - 1,
                    max(0, int(round((task.start_sec + k / target_fps) * spec.fps))),
                )
                for k in range(frames_per_clip)
            ]

            first_idx, last_idx = target_indices[0], target_indices[-1]
            cap.set(cv2.CAP_PROP_POS_FRAMES, first_idx)
            cur_idx = first_idx
            k = 0
            extracted: list[np.ndarray] = []

            while k < len(target_indices) and cur_idx <= last_idx:
                ok, frame = cap.read()
                if not ok:
                    break
                frame = resize_frame(frame, width)
                while k < len(target_indices) and target_indices[k] <= cur_idx:
                    out_file = clip_frames_dir / f"frame_{k + 1:04d}.jpg"
                    if not cv2.imwrite(str(out_file), frame, encode_params):
                        raise RuntimeError(f"Failed to write {out_file}")
                    extracted.append(frame)
                    k += 1
                cur_idx += 1

            while k < len(target_indices) and extracted:
                last_frame = extracted[-1]
                out_file = clip_frames_dir / f"frame_{k + 1:04d}.jpg"
                if not cv2.imwrite(str(out_file), last_frame, encode_params):
                    raise RuntimeError(f"Failed to write {out_file}")
                extracted.append(last_frame)
                k += 1

            if len(extracted) != frames_per_clip:
                raise RuntimeError(
                    f"{clip_id}: expected {frames_per_clip} frames, got {len(extracted)}"
                )

            out_h, out_w = extracted[0].shape[:2]
            clip_path_str = ""
            if not skip_clips:
                clip_mp4 = clips_dir / f"{clip_id}.mp4"
                encode_clip_ffmpeg(clip_frames_dir, clip_mp4, target_fps)
                clip_path_str = str(clip_mp4)

            build_clip_sheet(extracted, per_clip_sheets_dir / f"{clip_id}_sheet.jpg")
            end_sec = min(spec.duration, task.start_sec + clip_duration)
            meta_lbl = f"{task.start_sec:.1f}s->{end_sec:.1f}s | {cond} | {role} ({assigned_r1})"
            master_samples.append((clip_id, spec.path.name, meta_lbl, extracted))

            manifest_rows.append(
                {
                    "clip_id": clip_id,
                    "source_video": spec.path.name,
                    "role": role,
                    "assigned_r1": assigned_r1,
                    "conditions": cond,
                    "start_sec": f"{task.start_sec:.3f}",
                    "end_sec": f"{end_sec:.3f}",
                    "fps": f"{target_fps:g}",
                    "num_frames": frames_per_clip,
                    "width": out_w,
                    "height": out_h,
                    "frames_dir": str(clip_frames_dir),
                    "clip_path": clip_path_str,
                }
            )

            known = KNOWN_SOURCES.get(spec.path.name, {})
            sources_rows.append(
                {
                    "clip_id": clip_id,
                    "video_file": spec.path.name,
                    "source_type": known.get("source_type", "[FILL: tu_quay / dashcam_nguoi_than / creative_commons]"),
                    "url_or_owner": known.get("url_or_owner", "[FILL: URL hoac ten viet tat]"),
                    "licence_or_consent": known.get("licence_or_consent", "[FILL: CC BY 4.0 / dong y noi bo]"),
                    "recorded_date": known.get("recorded_date", "[FILL: YYYY-MM-DD]"),
                    "location": known.get("location", "[FILL: Quan/Tinh]"),
                    "start_time": fmt_hhmmss(task.start_sec),
                    "scene": "[FILL: giao lo co den / vach ro / hem-vach mo / nhieu bien]",
                    "conditions": cond,
                    "overlap": "yes" if role == "overlap" else "no",
                    "note": "",
                }
            )
            print(
                f"[{clip_id}] {spec.path.name} ({task.start_sec:.2f}s->{end_sec:.2f}s) | "
                f"{frames_per_clip} frames ({out_w}x{out_h}) | {cond} | {role} ({assigned_r1})"
            )

        build_master_sheet(master_samples, contact_sheet_path)

        manifest_fields = [
            "clip_id",
            "source_video",
            "role",
            "assigned_r1",
            "conditions",
            "start_sec",
            "end_sec",
            "fps",
            "num_frames",
            "width",
            "height",
            "frames_dir",
            "clip_path",
        ]
        with manifest_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=manifest_fields)
            writer.writeheader()
            writer.writerows(manifest_rows)

        sources_fields = [
            "clip_id",
            "video_file",
            "source_type",
            "url_or_owner",
            "licence_or_consent",
            "recorded_date",
            "location",
            "start_time",
            "scene",
            "conditions",
            "overlap",
            "note",
        ]
        with sources_csv_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=sources_fields)
            writer.writeheader()
            writer.writerows(sources_rows)

        print(f"Done: {len(manifest_rows)} clips, {len(manifest_rows) * frames_per_clip} frames")
        print(f"  manifest     -> {manifest_path}")
        print(f"  sources.csv  -> {sources_csv_path}")
        print(f"  contactsheet -> {contact_sheet_path}")
    finally:
        for cap in caps.values():
            cap.release()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Extract clips, JPEG frames, contact sheets, and sources.csv for Lab Day 20."
    )
    parser.add_argument("--input", type=Path, default=None, help="Single source video path.")
    parser.add_argument(
        "--inputs", nargs="+", type=Path, default=None, help="One or more source video paths."
    )
    parser.add_argument(
        "--frames-dir",
        type=Path,
        default=Path(r"E:\VinUni\Labs\Day20\data\frames"),
        help="Output directory for extracted JPEG frames.",
    )
    parser.add_argument(
        "--clips-dir",
        type=Path,
        default=Path(r"E:\VinUni\Labs\Day20\data\clips"),
        help="Output directory for encoded CVAT MP4 clips.",
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        default=Path(r"E:\VinUni\Labs\Day20\data\manifest.csv"),
        help="Output manifest CSV path.",
    )
    parser.add_argument(
        "--sources-csv",
        type=Path,
        default=Path(r"E:\VinUni\Labs\Day20\submission\sources.csv"),
        help="Output Lab Day 20 sources.csv path.",
    )
    parser.add_argument(
        "--contact-sheet",
        type=Path,
        default=Path(r"E:\VinUni\Labs\Day20\submission\contact_sheet.jpg"),
        help="Output overview contact sheet JPG.",
    )
    parser.add_argument(
        "--per-clip-sheets-dir",
        type=Path,
        default=Path(r"E:\VinUni\Labs\Day20\data\contact_sheets"),
        help="Output directory for per-clip 5x4 contact sheets.",
    )
    parser.add_argument("--num-clips", type=int, default=10, help="Total number of clips.")
    parser.add_argument("--frames-per-clip", type=int, default=20, help="Frames per clip.")
    parser.add_argument("--target-fps", type=float, default=5.0, help="Sampling FPS.")
    parser.add_argument("--width", type=int, default=1280, help="Target frame width.")
    parser.add_argument("--jpeg-quality", type=int, default=95, help="JPEG quality (1-100).")
    parser.add_argument("--skip-clips", action="store_true", help="Skip MP4 clip encoding.")
    args = parser.parse_args()
    if not args.inputs and not args.input:
        parser.error("Provide --input or --inputs.")
    return args


def main() -> None:
    args = parse_args()
    input_paths = list(args.inputs) if args.inputs else [args.input]
    extract_all(
        input_paths=input_paths,
        frames_dir=args.frames_dir,
        clips_dir=args.clips_dir,
        manifest_path=args.manifest,
        sources_csv_path=args.sources_csv,
        contact_sheet_path=args.contact_sheet,
        per_clip_sheets_dir=args.per_clip_sheets_dir,
        num_clips=args.num_clips,
        frames_per_clip=args.frames_per_clip,
        target_fps=args.target_fps,
        width=args.width,
        jpeg_quality=args.jpeg_quality,
        skip_clips=args.skip_clips,
    )


if __name__ == "__main__":
    main()
