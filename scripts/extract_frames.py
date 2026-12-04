"""Extract evenly spaced clips and JPEG frames from a road video for Lab Day 20."""

from __future__ import annotations

import argparse
import csv
import subprocess
from pathlib import Path

import cv2


ROLE_MAP: dict[str, tuple[str, str]] = {
    "clip_01": ("overlap", "Kien + Khanh"),
    "clip_02": ("private", "Kien"),
    "clip_03": ("private", "Kien"),
    "clip_04": ("private", "Kien"),
    "clip_05": ("private", "Khanh"),
    "clip_06": ("private", "Khanh"),
    "clip_07": ("private", "Khanh"),
    "clip_08": ("private", "Diep"),
    "clip_09": ("private", "Diep"),
    "clip_10": ("private", "Bao"),
}


def compute_start_times(duration: float, clip_duration: float, num_clips: int) -> list[float]:
    """Return evenly spaced start timestamps in seconds across the video."""
    if num_clips <= 0:
        return []
    if num_clips == 1:
        return [max(0.0, 0.5 * (duration - clip_duration))]

    start_margin = 0.05 * duration
    end_margin = 0.95 * duration - clip_duration
    if end_margin <= start_margin:
        start_margin = 0.0
        end_margin = max(0.0, duration - clip_duration)

    if end_margin <= start_margin:
        return [0.0 for _ in range(num_clips)]

    step = (end_margin - start_margin) / (num_clips - 1)
    return [start_margin + i * step for i in range(num_clips)]


def resize_frame(frame, target_width: int):
    """Resize frame to target_width while keeping aspect ratio and even height."""
    h, w = frame.shape[:2]
    if target_width <= 0 or w == target_width:
        return frame
    new_h = max(2, (int(round(h * (target_width / w))) // 2) * 2)
    return cv2.resize(frame, (target_width, new_h), interpolation=cv2.INTER_AREA)


def encode_clip_ffmpeg(frames_subdir: Path, clip_path: Path, fps: float) -> None:
    """Encode frame_%04d.jpg inside frames_subdir to an H.264 MP4 clip for CVAT."""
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


def extract_clips(
    input_path: Path,
    frames_dir: Path,
    clips_dir: Path,
    manifest_path: Path,
    num_clips: int,
    frames_per_clip: int,
    target_fps: float,
    width: int,
    jpeg_quality: int,
    skip_clips: bool,
) -> None:
    """Extract frames and encode clips, writing a manifest CSV."""
    if not input_path.is_file():
        raise FileNotFoundError(f"Input video not found: {input_path}")

    cap = cv2.VideoCapture(str(input_path))
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open video: {input_path}")

    try:
        src_fps = float(cap.get(cv2.CAP_PROP_FPS) or 0.0)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        if src_fps <= 0.0 or total_frames <= 0:
            raise RuntimeError(
                f"Invalid video metadata (fps={src_fps}, total_frames={total_frames})."
            )

        duration = total_frames / src_fps
        clip_duration = frames_per_clip / target_fps
        starts = compute_start_times(duration, clip_duration, num_clips)

        frames_dir.mkdir(parents=True, exist_ok=True)
        manifest_path.parent.mkdir(parents=True, exist_ok=True)

        rows: list[dict[str, str | int | float]] = []
        encode_params = [cv2.IMWRITE_JPEG_QUALITY, jpeg_quality]

        for idx, start_sec in enumerate(starts, start=1):
            clip_id = f"clip_{idx:02d}"
            role, assigned_r1 = ROLE_MAP.get(clip_id, ("private", "Unassigned"))
            clip_frames_dir = frames_dir / clip_id
            clip_frames_dir.mkdir(parents=True, exist_ok=True)

            target_indices = [
                min(total_frames - 1, max(0, int(round((start_sec + k / target_fps) * src_fps))))
                for k in range(frames_per_clip)
            ]

            first_idx = target_indices[0]
            last_idx = target_indices[-1]
            cap.set(cv2.CAP_PROP_POS_FRAMES, first_idx)

            cur_idx = first_idx
            k = 0
            out_w = 0
            out_h = 0
            last_valid_frame = None

            while k < len(target_indices) and cur_idx <= last_idx:
                ok, frame = cap.read()
                if not ok:
                    break
                frame = resize_frame(frame, width)
                last_valid_frame = frame
                out_h, out_w = frame.shape[:2]

                while k < len(target_indices) and target_indices[k] <= cur_idx:
                    out_file = clip_frames_dir / f"frame_{k + 1:04d}.jpg"
                    if not cv2.imwrite(str(out_file), frame, encode_params):
                        raise RuntimeError(f"Failed to write {out_file}")
                    k += 1

                cur_idx += 1

            while k < len(target_indices) and last_valid_frame is not None:
                out_file = clip_frames_dir / f"frame_{k + 1:04d}.jpg"
                if not cv2.imwrite(str(out_file), last_valid_frame, encode_params):
                    raise RuntimeError(f"Failed to write {out_file}")
                k += 1

            if k != frames_per_clip:
                raise RuntimeError(
                    f"{clip_id}: expected {frames_per_clip} frames, extracted {k}."
                )

            clip_path_str = ""
            if not skip_clips:
                clip_mp4 = clips_dir / f"{clip_id}.mp4"
                encode_clip_ffmpeg(clip_frames_dir, clip_mp4, target_fps)
                clip_path_str = str(clip_mp4)

            end_sec = min(duration, start_sec + clip_duration)
            rows.append(
                {
                    "clip_id": clip_id,
                    "role": role,
                    "assigned_r1": assigned_r1,
                    "start_sec": f"{start_sec:.3f}",
                    "end_sec": f"{end_sec:.3f}",
                    "fps": f"{target_fps:g}",
                    "num_frames": frames_per_clip,
                    "width": out_w,
                    "height": out_h,
                    "frames_dir": str(clip_frames_dir),
                    "clip_path": clip_path_str,
                }
            )
            print(
                f"[{clip_id}] {start_sec:.2f}s->{end_sec:.2f}s | {frames_per_clip} frames "
                f"({out_w}x{out_h}) | {role} ({assigned_r1})"
            )

        fieldnames = [
            "clip_id",
            "role",
            "assigned_r1",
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
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)

        print(f"Done: {len(rows)} clips, {len(rows) * frames_per_clip} frames -> {manifest_path}")
    finally:
        cap.release()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Extract evenly spaced clips and JPEG frames for Lab Day 20."
    )
    parser.add_argument("--input", required=True, type=Path, help="Path to source MP4 video.")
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
        help="Output directory for encoded CVAT-ready MP4 clips.",
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        default=Path(r"E:\VinUni\Labs\Day20\data\manifest.csv"),
        help="Output CSV manifest path.",
    )
    parser.add_argument("--num-clips", type=int, default=10, help="Number of clips to extract.")
    parser.add_argument(
        "--frames-per-clip", type=int, default=20, help="Frames to extract per clip."
    )
    parser.add_argument("--target-fps", type=float, default=5.0, help="Sampling FPS per clip.")
    parser.add_argument(
        "--width", type=int, default=1280, help="Target frame width (0 keeps original)."
    )
    parser.add_argument("--jpeg-quality", type=int, default=95, help="JPEG quality (1-100).")
    parser.add_argument(
        "--skip-clips",
        action="store_true",
        help="Skip encoding MP4 clips with ffmpeg (write JPEG frames only).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    extract_clips(
        input_path=args.input,
        frames_dir=args.frames_dir,
        clips_dir=args.clips_dir,
        manifest_path=args.manifest,
        num_clips=args.num_clips,
        frames_per_clip=args.frames_per_clip,
        target_fps=args.target_fps,
        width=args.width,
        jpeg_quality=args.jpeg_quality,
        skip_clips=args.skip_clips,
    )


if __name__ == "__main__":
    main()
