"""Post-process CVAT for video 1.1 XML exports to resolve QCV-21, QCV-22, and QCV-24 issues."""

from __future__ import annotations

import argparse
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

from cvat_xml import (
    ShapeObs,
    parse_cvat_xml,
    polyline_row_deviation,
    shape_similarity,
)

STATIC_ATTRS = {("traffic_sign", "group")}


def _interp_coords(c1: tuple[float, ...], c2: tuple[float, ...], t: float) -> tuple[float, ...]:
    if len(c1) != len(c2):
        return c1
    return tuple(round(a + t * (b - a), 2) for a, b in zip(c1, c2))


def stitch_handoffs(tracks: dict[int, list[ShapeObs]]) -> dict[int, list[ShapeObs]]:
    """Merge tracks broken by 1-2 frame ID switches (QCV-21b)."""
    changed = True
    while changed:
        changed = False
        tids = sorted(tracks)
        for tid_a in tids:
            if tid_a not in tracks or not tracks[tid_a]:
                continue
            end_obs = tracks[tid_a][-1]
            best_b: int | None = None
            best_score = 0.0
            for tid_b in tids:
                if tid_b == tid_a or tid_b not in tracks or not tracks[tid_b]:
                    continue
                start_obs = tracks[tid_b][0]
                if (
                    end_obs.label != start_obs.label
                    or end_obs.shape_type != start_obs.shape_type
                ):
                    continue
                gap = start_obs.frame - end_obs.frame
                if not (1 <= gap <= 2):
                    continue
                score, dev = shape_similarity(end_obs, start_obs, poly_thresh=25.0)
                is_same = (
                    (dev <= 12.0)
                    if end_obs.shape_type == "polyline" and dev is not None
                    else (score >= 0.5)
                )
                if is_same and score > best_score:
                    best_score = score
                    best_b = tid_b
            if best_b is not None:
                b_obs = tracks.pop(best_b)
                start_obs = b_obs[0]
                gap = start_obs.frame - end_obs.frame
                if gap == 2:
                    mid = ShapeObs(
                        track_id=tid_a,
                        label=end_obs.label,
                        shape_type=end_obs.shape_type,
                        frame=end_obs.frame + 1,
                        coords=_interp_coords(end_obs.coords, start_obs.coords, 0.5),
                        occluded=True,
                        keyframe=False,
                        attributes=dict(end_obs.attributes),
                    )
                    tracks[tid_a].append(mid)
                for obs in b_obs:
                    obs.track_id = tid_a
                    tracks[tid_a].append(obs)
                tracks[tid_a].sort(key=lambda s: s.frame)
                changed = True
                break
    return tracks


def stabilize_attributes(tracks: dict[int, list[ShapeObs]]) -> None:
    """Fix 1-2 frame attribute flickers and lock static attributes (QCV-22)."""
    for obs_list in tracks.values():
        if len(obs_list) < 2:
            continue
        attr_names = sorted({k for o in obs_list for k in o.attributes})
        for attr in attr_names:
            if (obs_list[0].label, attr) in STATIC_ATTRS:
                vals = [o.attributes.get(attr, "") for o in obs_list if o.attributes.get(attr, "")]
                if vals:
                    majority = Counter(vals).most_common(1)[0][0]
                    for o in obs_list:
                        o.attributes[attr] = majority
                continue

            changed = True
            while changed:
                changed = False
                for i in range(1, len(obs_list)):
                    prev_v = obs_list[i - 1].attributes.get(attr, "")
                    cur_v = obs_list[i].attributes.get(attr, "")
                    if cur_v == prev_v:
                        continue
                    if i + 1 < len(obs_list):
                        next_v = obs_list[i + 1].attributes.get(attr, "")
                        if (
                            next_v == prev_v
                            and obs_list[i + 1].frame - obs_list[i].frame <= 2
                        ):
                            obs_list[i].attributes[attr] = prev_v
                            changed = True
                            break
                    if i + 2 < len(obs_list):
                        next2_v = obs_list[i + 2].attributes.get(attr, "")
                        if (
                            next2_v == prev_v
                            and obs_list[i + 2].frame - obs_list[i].frame <= 2
                        ):
                            obs_list[i].attributes[attr] = prev_v
                            obs_list[i + 1].attributes[attr] = prev_v
                            changed = True
                            break


def drop_same_frame_duplicates(tracks: dict[int, list[ShapeObs]]) -> dict[int, list[ShapeObs]]:
    """Remove duplicate overlapping observations of the same class on one frame (QCV-21a)."""
    track_lens = {tid: len(obs) for tid, obs in tracks.items()}
    by_frame: dict[int, list[tuple[int, ShapeObs]]] = {}
    for tid, obs_list in tracks.items():
        for obs in obs_list:
            by_frame.setdefault(obs.frame, []).append((tid, obs))

    to_drop: set[tuple[int, int]] = set()
    for frame, items in sorted(by_frame.items()):
        n = len(items)
        for i in range(n):
            tid_a, sa = items[i]
            if (tid_a, frame) in to_drop:
                continue
            for j in range(i + 1, n):
                tid_b, sb = items[j]
                if (tid_b, frame) in to_drop:
                    continue
                if sa.label != sb.label or sa.shape_type != sb.shape_type:
                    continue
                score, dev = shape_similarity(sa, sb, poly_thresh=25.0)
                is_dup = (
                    (dev <= 5.0)
                    if sa.shape_type == "polyline" and dev is not None
                    else (score >= 0.7)
                )
                if is_dup:
                    if (track_lens[tid_a], -tid_a) >= (track_lens[tid_b], -tid_b):
                        to_drop.add((tid_b, frame))
                    else:
                        to_drop.add((tid_a, frame))
                        break

    cleaned: dict[int, list[ShapeObs]] = {}
    for tid, obs_list in tracks.items():
        kept = [o for o in obs_list if (tid, o.frame) not in to_drop]
        if kept:
            cleaned[tid] = kept
    return cleaned


def clean_lifecycle(tracks: dict[int, list[ShapeObs]]) -> dict[int, list[ShapeObs]]:
    """Drop 1-frame noise tracks and mark remaining internal gaps occluded (QCV-24)."""
    cleaned: dict[int, list[ShapeObs]] = {}
    for tid, obs_list in sorted(tracks.items()):
        if len(obs_list) <= 1:
            continue
        for idx in range(1, len(obs_list)):
            if obs_list[idx].frame - obs_list[idx - 1].frame > 1:
                obs_list[idx - 1].occluded = True
                obs_list[idx].occluded = True
        cleaned[tid] = obs_list
    return cleaned


def apply_clip09_review(tracks: dict[int, list[ShapeObs]]) -> dict[int, list[ShapeObs]]:
    """Apply visually verified cleanup for clip_09 (Bao's private clip)."""
    kept: dict[int, list[ShapeObs]] = {}

    if 1 in tracks:
        kept[1] = tracks[1]

    for tid in (2, 3):
        if tid in tracks:
            for obs in tracks[tid]:
                obs.attributes["style"] = "dashed"
                obs.attributes["color"] = "white"
            kept[tid] = tracks[tid]

    if 4 in tracks:
        for obs in tracks[4]:
            obs.attributes["style"] = "solid"
            obs.attributes["color"] = "white"
        kept[4] = tracks[4]

    # Stitch blue indication traffic sign on right (#10 f9..11, #12 f15..17, #13 f18..19)
    sign_parts: list[ShapeObs] = []
    for tid in (10, 12, 13):
        sign_parts.extend(tracks.get(tid, []))
    if sign_parts:
        sign_parts.sort(key=lambda s: s.frame)
        by_f = {s.frame: s for s in sign_parts}
        # Linearly fill gap frames 12..14 between f11 and f15
        if 11 in by_f and 15 in by_f:
            c11 = by_f[11].coords
            c15 = by_f[15].coords
            for f in (12, 13, 14):
                t = (f - 11) / 4.0
                by_f[f] = ShapeObs(
                    track_id=5,
                    label="traffic_sign",
                    shape_type="box",
                    frame=f,
                    coords=_interp_coords(c11, c15, t),
                    occluded=False,
                    keyframe=False,
                    attributes={"group": "indication"},
                )
        stitched_sign: list[ShapeObs] = []
        for f in sorted(by_f):
            obs = by_f[f]
            obs.track_id = 5
            obs.attributes["group"] = "indication"
            stitched_sign.append(obs)
        kept[5] = stitched_sign

    return kept


def write_cvat_xml(
    tracks: dict[int, list[ShapeObs]], template_path: Path, out_path: Path
) -> None:
    """Write tracks into CVAT for video 1.1 XML preserving <meta> from template_path."""
    src_tree = ET.parse(template_path)
    src_root = src_tree.getroot()

    root = ET.Element("annotations")
    ver = src_root.find("version")
    if ver is not None:
        root.append(ver)
    else:
        v_el = ET.SubElement(root, "version")
        v_el.text = "1.1"
    meta = src_root.find("meta")
    if meta is not None:
        root.append(meta)

    for new_id, (_old_id, obs_list) in enumerate(sorted(tracks.items())):
        if not obs_list:
            continue
        t_el = ET.SubElement(
            root,
            "track",
            {"id": str(new_id), "label": obs_list[0].label, "source": "manual"},
        )
        for idx, obs in enumerate(obs_list):
            is_kf = "1" if (idx == 0 or idx == len(obs_list) - 1 or obs.keyframe) else "0"
            attrs_xml = {
                "frame": str(obs.frame),
                "outside": "0",
                "occluded": "1" if obs.occluded else "0",
                "keyframe": is_kf,
            }
            if obs.shape_type == "box":
                xtl, ytl, xbr, ybr = obs.coords
                attrs_xml.update(
                    {
                        "xtl": f"{xtl:.2f}",
                        "ytl": f"{ytl:.2f}",
                        "xbr": f"{xbr:.2f}",
                        "ybr": f"{ybr:.2f}",
                        "z_order": "0",
                    }
                )
                s_el = ET.SubElement(t_el, "box", attrs_xml)
            else:
                pts_str = ";".join(f"{x:.2f},{y:.2f}" for x, y in obs.points)
                attrs_xml.update({"points": pts_str, "z_order": "0"})
                s_el = ET.SubElement(t_el, obs.shape_type, attrs_xml)
            for k, v in sorted(obs.attributes.items()):
                a_el = ET.SubElement(s_el, "attribute", {"name": k})
                a_el.text = v

    out_path.parent.mkdir(parents=True, exist_ok=True)
    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write(out_path, encoding="utf-8", xml_declaration=True)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Clean QCV-21/22/24 track issues in CVAT for video 1.1 XML files."
    )
    parser.add_argument("--input", required=True, type=Path, help="Input CVAT XML path.")
    parser.add_argument("--output", required=True, type=Path, help="Output cleaned CVAT XML path.")
    parser.add_argument(
        "--clip09-review",
        action="store_true",
        help="Apply visually verified cleanup rules for clip_09 (Bao).",
    )
    args = parser.parse_args()

    tracks = parse_cvat_xml(args.input)
    if args.clip09_review:
        tracks = apply_clip09_review(tracks)
    else:
        tracks = stitch_handoffs(tracks)
        stabilize_attributes(tracks)
        tracks = drop_same_frame_duplicates(tracks)
        tracks = clean_lifecycle(tracks)

    write_cvat_xml(tracks, args.input, args.output)
    print(f"Cleaned {args.input.name} -> {args.output.name} ({len(tracks)} active tracks)")


if __name__ == "__main__":
    main()
