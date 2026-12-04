"""Shared CVAT XML parser and geometry/agreement metrics for Lab Day 20."""

from __future__ import annotations

import math
import xml.etree.ElementTree as ET
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

try:
    import cv2  # type: ignore
    import numpy as np  # type: ignore
except ImportError:  # pragma: no cover - fallback to pure-Python polygon IoU
    cv2 = None
    np = None


@dataclass
class ShapeObs:
    """Single shape observation on one frame."""

    track_id: int
    label: str
    shape_type: str  # "box" | "polygon" | "polyline"
    frame: int
    coords: tuple[float, ...]  # box: (xtl, ytl, xbr, ybr); poly/line: flat (x0, y0, ...)
    occluded: bool = False
    keyframe: bool = False
    attributes: dict[str, str] = field(default_factory=dict)

    @property
    def points(self) -> list[tuple[float, float]]:
        if self.shape_type == "box":
            xtl, ytl, xbr, ybr = self.coords
            return [(xtl, ytl), (xbr, ytl), (xbr, ybr), (xtl, ybr)]
        return [(self.coords[i], self.coords[i + 1]) for i in range(0, len(self.coords), 2)]


def _parse_bool(val: str | None) -> bool:
    return (val or "").strip().lower() in {"1", "true", "yes"}


def _parse_points(points_str: str) -> tuple[float, ...]:
    coords: list[float] = []
    for pair in points_str.strip().split(";"):
        pair = pair.strip()
        if not pair:
            continue
        x_str, y_str = pair.split(",")
        coords.extend((float(x_str), float(y_str)))
    return tuple(coords)


def _extract_attributes(elem: ET.Element) -> tuple[dict[str, str], bool]:
    attrs: dict[str, str] = {}
    attr_occluded = False
    for attr_el in elem.findall("attribute"):
        name = (attr_el.get("name") or "").strip()
        val = (attr_el.text or "").strip()
        if not name:
            continue
        if name.lower() == "occluded":
            attr_occluded = _parse_bool(val)
        else:
            attrs[name] = val
    return attrs, attr_occluded


def parse_cvat_xml(path: Path) -> dict[int, list[ShapeObs]]:
    """Parse CVAT for video 1.1 (<track>) or images 1.1 (<image>) into {track_id: [ShapeObs]}."""
    tree = ET.parse(path)
    root = tree.getroot()
    tracks: dict[int, list[ShapeObs]] = defaultdict(list)

    for track_el in root.findall("track"):
        track_id = int(track_el.get("id", "0"))
        label = (track_el.get("label") or "").strip()
        for child in track_el:
            tag = child.tag.lower()
            if tag not in {"box", "polygon", "polyline"}:
                continue
            if _parse_bool(child.get("outside")):
                continue
            frame = int(child.get("frame", "0"))
            attrs, attr_occ = _extract_attributes(child)
            occluded = _parse_bool(child.get("occluded")) or attr_occ
            keyframe = _parse_bool(child.get("keyframe"))
            if tag == "box":
                coords = (
                    float(child.get("xtl", "0")),
                    float(child.get("ytl", "0")),
                    float(child.get("xbr", "0")),
                    float(child.get("ybr", "0")),
                )
            else:
                coords = _parse_points(child.get("points", ""))
                if len(coords) < 4:
                    continue
            tracks[track_id].append(
                ShapeObs(
                    track_id=track_id,
                    label=label,
                    shape_type=tag,
                    frame=frame,
                    coords=coords,
                    occluded=occluded,
                    keyframe=keyframe,
                    attributes=attrs,
                )
            )

    if not tracks:
        next_synth_id = 1
        for img_el in root.findall("image"):
            frame = int(img_el.get("id", "0"))
            for child in img_el:
                tag = child.tag.lower()
                if tag not in {"box", "polygon", "polyline"}:
                    continue
                label = (child.get("label") or "").strip()
                attrs, attr_occ = _extract_attributes(child)
                occluded = _parse_bool(child.get("occluded")) or attr_occ
                if tag == "box":
                    coords = (
                        float(child.get("xtl", "0")),
                        float(child.get("ytl", "0")),
                        float(child.get("xbr", "0")),
                        float(child.get("ybr", "0")),
                    )
                else:
                    coords = _parse_points(child.get("points", ""))
                    if len(coords) < 4:
                        continue
                tracks[next_synth_id].append(
                    ShapeObs(
                        track_id=next_synth_id,
                        label=label,
                        shape_type=tag,
                        frame=frame,
                        coords=coords,
                        occluded=occluded,
                        keyframe=True,
                        attributes=attrs,
                    )
                )
                next_synth_id += 1

    for tid in tracks:
        tracks[tid].sort(key=lambda s: s.frame)
    return dict(tracks)


def group_by_frame(
    tracks: dict[int, list[ShapeObs]], step: int = 1
) -> dict[int, list[ShapeObs]]:
    """Group active observations by frame index, optionally filtering by frame % step == 0."""
    by_frame: dict[int, list[ShapeObs]] = defaultdict(list)
    for obs_list in tracks.values():
        for obs in obs_list:
            if step <= 1 or obs.frame % step == 0:
                by_frame[obs.frame].append(obs)
    return dict(sorted(by_frame.items()))


def box_iou(b1: tuple[float, ...], b2: tuple[float, ...]) -> float:
    x1 = max(b1[0], b2[0])
    y1 = max(b1[1], b2[1])
    x2 = min(b1[2], b2[2])
    y2 = min(b1[3], b2[3])
    inter = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    if inter <= 0.0:
        return 0.0
    a1 = max(0.0, b1[2] - b1[0]) * max(0.0, b1[3] - b1[1])
    a2 = max(0.0, b2[2] - b2[0]) * max(0.0, b2[3] - b2[1])
    union = a1 + a2 - inter
    return inter / union if union > 0.0 else 0.0


def _point_in_poly(x: float, y: float, poly: list[tuple[float, float]]) -> bool:
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (
            x < (xj - xi) * (y - yi) / ((yj - yi) if (yj - yi) != 0 else 1e-12) + xi
        ):
            inside = not inside
        j = i
    return inside


def polygon_iou(p1: list[tuple[float, float]], p2: list[tuple[float, float]]) -> float:
    """Compute IoU between two polygons using cv2 rasterization or 64x64 grid fallback."""
    if len(p1) < 3 or len(p2) < 3:
        return 0.0
    xs = [pt[0] for pt in p1] + [pt[0] for pt in p2]
    ys = [pt[1] for pt in p1] + [pt[1] for pt in p2]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    w = max_x - min_x
    h = max_y - min_y
    if w <= 0.0 or h <= 0.0:
        return 0.0

    if cv2 is not None and np is not None:
        scale = min(1.0, 512.0 / max(w, h))
        gw = max(4, int(math.ceil(w * scale)) + 2)
        gh = max(4, int(math.ceil(h * scale)) + 2)
        m1 = np.zeros((gh, gw), dtype=np.uint8)
        m2 = np.zeros((gh, gw), dtype=np.uint8)
        arr1 = np.array(
            [[int(round((x - min_x) * scale)) + 1, int(round((y - min_y) * scale)) + 1] for x, y in p1],
            dtype=np.int32,
        )
        arr2 = np.array(
            [[int(round((x - min_x) * scale)) + 1, int(round((y - min_y) * scale)) + 1] for x, y in p2],
            dtype=np.int32,
        )
        cv2.fillPoly(m1, [arr1], 1)
        cv2.fillPoly(m2, [arr2], 1)
        inter = int(np.logical_and(m1, m2).sum())
        union = int(np.logical_or(m1, m2).sum())
        return inter / union if union > 0 else 0.0

    grid = 64
    inter = 0
    union = 0
    for gy in range(grid):
        cy = min_y + (gy + 0.5) * h / grid
        for gx in range(grid):
            cx = min_x + (gx + 0.5) * w / grid
            in1 = _point_in_poly(cx, cy, p1)
            in2 = _point_in_poly(cx, cy, p2)
            if in1 and in2:
                inter += 1
            if in1 or in2:
                union += 1
    return inter / union if union > 0 else 0.0


def _sample_x_at_y(poly: list[tuple[float, float]], y: float) -> float | None:
    xs: list[float] = []
    for i in range(len(poly) - 1):
        x1, y1 = poly[i]
        x2, y2 = poly[i + 1]
        if (y1 <= y <= y2) or (y2 <= y <= y1):
            if abs(y2 - y1) < 1e-9:
                xs.append(0.5 * (x1 + x2))
            else:
                t = (y - y1) / (y2 - y1)
                xs.append(x1 + t * (x2 - x1))
    return sum(xs) / len(xs) if xs else None


def polyline_row_deviation(
    p1: list[tuple[float, float]], p2: list[tuple[float, float]], samples: int = 25
) -> float:
    """Mean horizontal |x1(y) - x2(y)| over overlapping y-rows; fallback to symmetric point dist."""
    y1_min, y1_max = min(y for _, y in p1), max(y for _, y in p1)
    y2_min, y2_max = min(y for _, y in p2), max(y for _, y in p2)
    ov_min = max(y1_min, y2_min)
    ov_max = min(y1_max, y2_max)

    if ov_max > ov_min + 1e-6:
        diffs: list[float] = []
        for k in range(samples):
            y = ov_min + (k + 0.5) * (ov_max - ov_min) / samples
            x1 = _sample_x_at_y(p1, y)
            x2 = _sample_x_at_y(p2, y)
            if x1 is not None and x2 is not None:
                diffs.append(abs(x1 - x2))
        if diffs:
            return sum(diffs) / len(diffs)

    d12 = [min(math.hypot(x1 - x2, y1 - y2) for x2, y2 in p2) for x1, y1 in p1]
    d21 = [min(math.hypot(x1 - x2, y1 - y2) for x1, y1 in p1) for x2, y2 in p2]
    all_d = d12 + d21
    return sum(all_d) / len(all_d) if all_d else float("inf")


def shape_similarity(s1: ShapeObs, s2: ShapeObs, poly_thresh: float = 25.0) -> tuple[float, float | None]:
    """Return (iou_or_score_in_0_1, polyline_deviation_px_or_None)."""
    if s1.label != s2.label or s1.shape_type != s2.shape_type:
        return 0.0, None
    if s1.shape_type == "box":
        return box_iou(s1.coords, s2.coords), None
    if s1.shape_type == "polygon":
        return polygon_iou(s1.points, s2.points), None
    dev = polyline_row_deviation(s1.points, s2.points)
    if dev > poly_thresh:
        return 0.0, dev
    score = max(0.01, 1.0 - dev / max(poly_thresh * 1.5, 1.0))
    return score, dev


def hungarian_max_weight(weights: list[list[float]]) -> list[tuple[int, int]]:
    """Solve maximum-weight bipartite matching in pure Python (O(n^3) Kuhn-Munkres)."""
    n_rows = len(weights)
    n_cols = len(weights[0]) if n_rows else 0
    if n_rows == 0 or n_cols == 0:
        return []

    n = max(n_rows, n_cols)
    max_w = max((w for row in weights for w in row), default=0.0)
    cost = [[max_w for _ in range(n)] for _ in range(n)]
    for i in range(n_rows):
        for j in range(n_cols):
            cost[i][j] = max_w - weights[i][j]

    u = [0.0] * (n + 1)
    v = [0.0] * (n + 1)
    p = [0] * (n + 1)
    way = [0] * (n + 1)

    for i in range(1, n + 1):
        p[0] = i
        j0 = 0
        minv = [float("inf")] * (n + 1)
        used = [False] * (n + 1)
        while True:
            used[j0] = True
            i0 = p[j0]
            delta = float("inf")
            j1 = 0
            for j in range(1, n + 1):
                if not used[j]:
                    cur = cost[i0 - 1][j - 1] - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j] = cur
                        way[j] = j0
                    if minv[j] < delta:
                        delta = minv[j]
                        j1 = j
            for j in range(n + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while True:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
            if j0 == 0:
                break

    pairs: list[tuple[int, int]] = []
    for j in range(1, n + 1):
        i = p[j]
        if 1 <= i <= n_rows and 1 <= j <= n_cols and weights[i - 1][j - 1] > 0.0:
            pairs.append((i - 1, j - 1))
    return pairs


def match_frame_shapes(
    shapes_a: list[ShapeObs],
    shapes_b: list[ShapeObs],
    iou_thresh: float = 0.5,
    poly_thresh: float = 25.0,
) -> list[tuple[ShapeObs, ShapeObs, float, float | None]]:
    """Hungarian-match shapes within one frame grouped by (label, shape_type)."""
    groups_a: dict[tuple[str, str], list[ShapeObs]] = defaultdict(list)
    groups_b: dict[tuple[str, str], list[ShapeObs]] = defaultdict(list)
    for s in shapes_a:
        groups_a[(s.label, s.shape_type)].append(s)
    for s in shapes_b:
        groups_b[(s.label, s.shape_type)].append(s)

    matches: list[tuple[ShapeObs, ShapeObs, float, float | None]] = []
    for key in sorted(set(groups_a) & set(groups_b)):
        la, lb = groups_a[key], groups_b[key]
        is_poly = key[1] == "polyline"
        weights: list[list[float]] = []
        devs: list[list[float | None]] = []
        for sa in la:
            w_row: list[float] = []
            d_row: list[float | None] = []
            for sb in lb:
                score, dev = shape_similarity(sa, sb, poly_thresh=poly_thresh)
                if not is_poly and score < iou_thresh:
                    score = 0.0
                w_row.append(score)
                d_row.append(dev)
            weights.append(w_row)
            devs.append(d_row)
        for ia, ib in hungarian_max_weight(weights):
            matches.append((la[ia], lb[ib], weights[ia][ib], devs[ia][ib]))
    return matches


def cohen_kappa(y1: list[str], y2: list[str]) -> float | None:
    """Compute Cohen's kappa for two aligned categorical label sequences."""
    n = len(y1)
    if n == 0 or n != len(y2):
        return None
    p_o = sum(1 for a, b in zip(y1, y2) if a == b) / n
    labels = set(y1) | set(y2)
    p_e = sum((y1.count(lbl) / n) * (y2.count(lbl) / n) for lbl in labels)
    if abs(1.0 - p_e) < 1e-12:
        return 1.0 if abs(p_o - 1.0) < 1e-12 else 0.0
    return (p_o - p_e) / (1.0 - p_e)


def count_flicker_events(tracks: dict[int, list[ShapeObs]]) -> tuple[int, int, int]:
    """Return (flicker_reversions, total_attr_transitions, total_step_pairs) across all tracks.

    A flicker reversion is counted when an attribute transitions A -> B and returns to A
    (or switches again within 2 steps, i.e., back-to-back changes within 2 frames).
    """
    flickers = 0
    raw_transitions = 0
    step_pairs = 0
    for obs_list in tracks.values():
        if len(obs_list) < 2:
            continue
        attr_names = sorted({k for obs in obs_list for k in obs.attributes})
        for attr in attr_names:
            seq = [obs.attributes.get(attr, "") for obs in obs_list]
            change_indices: list[int] = []
            for idx in range(1, len(seq)):
                step_pairs += 1
                if seq[idx] != seq[idx - 1]:
                    raw_transitions += 1
                    change_indices.append(idx)
            for k in range(1, len(change_indices)):
                prev_i = change_indices[k - 1]
                cur_i = change_indices[k]
                if cur_i - prev_i <= 2 and seq[cur_i] == seq[prev_i - 1]:
                    flickers += 1
    return flickers, raw_transitions, step_pairs


def mean_vertex_displacement(s1: ShapeObs, s2: ShapeObs) -> float:
    """Mean Euclidean displacement of corners/vertices between two observations."""
    p1 = s1.points
    p2 = s2.points
    if len(p1) == len(p2) and p1:
        return sum(math.hypot(a[0] - b[0], a[1] - b[1]) for a, b in zip(p1, p2)) / len(p1)
    c1 = (sum(x for x, _ in p1) / len(p1), sum(y for _, y in p1) / len(p1))
    c2 = (sum(x for x, _ in p2) / len(p2), sum(y for _, y in p2) / len(p2))
    return math.hypot(c1[0] - c2[0], c1[1] - c2[1])
