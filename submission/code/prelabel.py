"""Pre-label the lab clips and write CVAT video tracks."""

from __future__ import annotations

import argparse
import csv
import json
import os
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from xml.etree import ElementTree as ET

import cv2
import numpy as np
from scipy.optimize import linear_sum_assignment

from cvat_xml import box_iou


ROOT = Path(__file__).resolve().parents[1]
MODEL = "facebook/mask2former-swin-large-mapillary-vistas-panoptic"
MODEL_REVISION = "b9a3e9eb06a6477a741c98cf91cfca11e620e59d"
CLASSES = {
    "drivable": {"Road", "Service Lane"},
    "lane": {"Lane Marking - General"},
    "crosswalk": {"Crosswalk - Plain", "Lane Marking - Crosswalk"},
    "traffic_light": {"Traffic Light"},
    "traffic_sign": {"Traffic Sign (Front)"},
}
SHAPES = {"rectangle": "box", "polyline": "polyline", "polygon": "polygon"}


@dataclass
class Detection:
    label: str
    points: np.ndarray
    attributes: dict[str, str] = field(default_factory=dict)

    @property
    def box(self) -> tuple[float, float, float, float]:
        left, top = self.points.min(axis=0)
        right, bottom = self.points.max(axis=0)
        return float(left), float(top), float(right), float(bottom)


class Mapillary:
    def __init__(self, checkpoint: str, short_edge: int, device: str) -> None:
        import torch
        from transformers import Mask2FormerForUniversalSegmentation, Mask2FormerImageProcessor

        self.torch = torch
        self.device = device if device != "auto" else ("cuda" if torch.cuda.is_available() else "cpu")
        torch.set_num_threads(min(6, os.cpu_count() or 1))
        revision = MODEL_REVISION if checkpoint == MODEL else None
        self.processor = Mask2FormerImageProcessor.from_pretrained(checkpoint, revision=revision)
        self.processor.size = {"shortest_edge": short_edge, "longest_edge": round(short_edge * 1.8)}
        self.model = Mask2FormerForUniversalSegmentation.from_pretrained(
            checkpoint, revision=revision, use_safetensors=True
        ).to(self.device).eval()
        self.source_labels = {
            label_id: target
            for label_id, name in self.model.config.id2label.items()
            for target, source in CLASSES.items()
            if name in source
        }
        if set(self.source_labels.values()) != set(CLASSES):
            raise ValueError("Checkpoint is missing one or more Mapillary labels required by the lab")

    def segment(self, frame: np.ndarray) -> tuple[np.ndarray, list[dict]]:
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        inputs = self.processor(images=rgb, return_tensors="pt").to(self.device)
        # Interpolate only the final ID map to video size, not every query mask.
        with self.torch.inference_mode():
            outputs = self.model(**inputs)
            result = self.processor.post_process_panoptic_segmentation(
                outputs, threshold=0.45, overlap_mask_area_threshold=0.55, label_ids_to_fuse=set()
            )[0]
        if not result["segments_info"]:
            return np.zeros(frame.shape[:2], dtype=np.uint16), []
        ids = result["segmentation"].cpu().numpy().astype(np.uint16)
        # The model pads to multiples of 32. Crop padding in mask coordinates before rescaling.
        valid = inputs["pixel_mask"][0].cpu().numpy()
        rows = int(np.ceil(valid.any(axis=1).sum() * ids.shape[0] / valid.shape[0]))
        cols = int(np.ceil(valid.any(axis=0).sum() * ids.shape[1] / valid.shape[1]))
        height, width = frame.shape[:2]
        return cv2.resize(ids[:rows, :cols], (width, height), interpolation=cv2.INTER_NEAREST), result["segments_info"]

    def predict(self, frame: np.ndarray) -> list[Detection]:
        ids, segments = self.segment(frame)
        masks = {label: np.zeros(ids.shape, dtype=np.uint8) for label in ("drivable", "lane", "crosswalk")}
        detections = []
        for segment in segments:
            label = self.source_labels.get(segment["label_id"])
            if label is None:
                continue
            mask = (ids == segment["id"]).astype(np.uint8)
            if label in masks:
                masks[label] |= mask
            else:
                x, y, w, h = cv2.boundingRect(mask)
                if w >= 4 and h >= 4 and cv2.countNonZero(mask) >= 24:
                    points = np.array([(x, y), (x + w, y + h)], dtype=float)
                    detections.append(box_detection(label, points, frame))

        # The marked crossing and lane markings are part of the road surface.
        road = masks["drivable"] | masks["lane"] | masks["crosswalk"]
        road = cv2.morphologyEx(road, cv2.MORPH_CLOSE, np.ones((11, 11), np.uint8))
        contours = external_contours(road)
        if contours and cv2.contourArea(contours[0]) >= ids.size * 0.01:
            detections.append(Detection("drivable", road_polygon(contours[0])))

        crossing = cv2.morphologyEx(masks["crosswalk"], cv2.MORPH_CLOSE, np.ones((7, 55), np.uint8))
        for contour in external_contours(crossing):
            if cv2.contourArea(contour) >= 220:
                hull = cv2.convexHull(contour)
                perimeter = cv2.arcLength(hull, True)
                points = cv2.approxPolyDP(hull, 0.025 * perimeter, True).reshape(-1, 2)
                if len(points) >= 3:
                    detections.append(Detection("crosswalk", points.astype(float)))

        return detections + lane_geometry(masks["lane"], frame)


class YOLOPipeline:
    """YOLOP road masks plus the local YOLO detector's sign and traffic-light boxes."""

    def __init__(self, road_weights: Path, detector_weights: Path, device: str) -> None:
        import onnxruntime as ort
        import torch
        from ultralytics import YOLO

        self.device = device if device != "auto" else ("cuda" if torch.cuda.is_available() else "cpu")
        torch.set_num_threads(min(6, os.cpu_count() or 1))
        options = ort.SessionOptions()
        options.intra_op_num_threads = min(6, os.cpu_count() or 1)
        self.road = ort.InferenceSession(str(road_weights), options, providers=["CPUExecutionProvider"])
        self.detector = YOLO(detector_weights)
        labels = {"traffic light": "traffic_light", "sign": "traffic_sign",
                  "traffic sign": "traffic_sign", "stop sign": "traffic_sign"}
        self.box_labels = {key: labels[name.lower()] for key, name in self.detector.names.items()
                           if name.lower() in labels}
        if not self.box_labels:
            raise ValueError("Detector has no traffic light or sign classes")
        self.mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
        self.std = np.array([0.229, 0.224, 0.225], dtype=np.float32)

    def predict(self, frame: np.ndarray) -> list[Detection]:
        height, width = frame.shape[:2]
        _, _, input_h, input_w = self.road.get_inputs()[0].shape
        scale = min(input_w / width, input_h / height)
        resized_w, resized_h = round(width * scale), round(height * scale)
        left, top = (input_w - resized_w) // 2, (input_h - resized_h) // 2
        area = np.s_[top : top + resized_h, left : left + resized_w]
        canvas = np.full((input_h, input_w, 3), 114, dtype=np.uint8)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        canvas[area] = cv2.resize(rgb, (resized_w, resized_h), interpolation=cv2.INTER_AREA)
        tensor = ((canvas.astype(np.float32) / 255 - self.mean) / self.std).transpose(2, 0, 1)[None]
        road, lane = self.road.run(["drive_area_seg", "lane_line_seg"], {"images": tensor})
        road_mask, lane_mask = [cv2.resize(values.argmax(axis=1)[0][area].astype(np.uint8),
                                          (width, height), interpolation=cv2.INTER_NEAREST)
                                 for values in (road, lane)]
        detections = []
        contours = external_contours(road_mask)
        if contours and cv2.contourArea(contours[0]) >= width * height * 0.01:
            detections.append(Detection("drivable", road_polygon(contours[0])))
        detections.extend(lane_geometry(lane_mask, frame))

        result = self.detector.predict(frame, imgsz=960, conf=0.25, classes=list(self.box_labels),
                                       device=self.device, verbose=False)[0].boxes
        for class_id, box in zip(result.cls.cpu().numpy(), result.xyxy.cpu().numpy()):
            left, top, right, bottom = box
            if right - left >= 4 and bottom - top >= 4:
                label = self.box_labels[int(class_id)]
                detections.append(box_detection(label, box.astype(float).reshape(2, 2), frame))
        return detections


def box_detection(label: str, points: np.ndarray, frame: np.ndarray) -> Detection:
    if label != "traffic_light":
        return Detection(label, points)
    (x1, y1), (x2, y2) = np.rint(points).astype(int)
    hsv = cv2.cvtColor(frame[y1:y2, x1:x2], cv2.COLOR_BGR2HSV)
    hue, sat, value = np.moveaxis(hsv, -1, 0)
    bright = (sat >= 125) & (value >= 175)
    ranges = {"red": (hue <= 9) | (hue >= 170), "yellow": (hue >= 15) & (hue <= 34),
              "green": (hue >= 42) & (hue <= 92)}
    scores = sorted(((np.count_nonzero(bright & mask), color) for color, mask in ranges.items()), reverse=True)
    strongest, color = scores[0]
    if strongest < max(4, 0.018 * hue.size) or strongest < 2 * scores[1][0]:
        color = "unknown"
    return Detection(label, points, {"color": color})


def external_contours(mask: np.ndarray) -> list[np.ndarray]:
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    return sorted(contours, key=cv2.contourArea, reverse=True)


def road_polygon(contour: np.ndarray) -> np.ndarray:
    perimeter = cv2.arcLength(contour, True)
    for fraction in np.geomspace(0.002, 0.05, num=30):
        points = cv2.approxPolyDP(contour, fraction * perimeter, True).reshape(-1, 2).astype(float)
        if len(points) <= 12:
            break
    while len(points) < 6:
        edges = np.roll(points, -1, axis=0) - points
        index = np.linalg.norm(edges, axis=1).argmax()
        points = np.insert(points, index + 1, points[index] + edges[index] / 2, axis=0)
    return points


def lane_geometry(mask: np.ndarray, frame: np.ndarray) -> list[Detection]:
    _, components, stats, _ = cv2.connectedComponentsWithStats(mask)
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    detections = []
    for index, (_, top, _, height, area) in enumerate(stats[1:], start=1):
        if height < 20 or area < 45 or area / height > 32:
            continue
        rows, cols = np.nonzero(components[top : top + height] == index)
        levels = np.linspace(height - 1, 0, num=6)
        rows_present = np.unique(rows)
        row_centers = [np.median(cols[rows == y]) for y in rows_present]
        centers = np.interp(levels, rows_present, row_centers)
        points = np.column_stack((centers, top + levels))
        colors = hsv[rows + top, cols]
        yellow = (colors[:, 0] >= 12) & (colors[:, 0] <= 42) & (colors[:, 1] >= 78)
        detections.append(Detection("lane", points, {"color": "yellow" if yellow.mean() >= 0.45 else "white"}))
    return detections


def match_cost(history: list[tuple[int, Detection]], frame: int, detection: Detection) -> float:
    last_frame, previous = history[-1]
    gap = frame - last_frame
    if previous.label != detection.label:
        return 1000.0
    if previous.label == "lane":
        a, b = previous.points[::-1], detection.points[::-1]
        start = max(a[0, 1], b[0, 1])
        stop = min(a[-1, 1], b[-1, 1])
        if stop - start < 7:
            return 1000.0
        y = np.linspace(start, stop, 5)
        offset = np.abs(np.interp(y, a[:, 1], a[:, 0]) - np.interp(y, b[:, 1], b[:, 0])).mean()
        return float(offset / (22 + 4 * (gap - 1)) + 0.1 * (gap - 1))

    box = np.array(previous.box)
    target = np.array(detection.box)
    if len(history) > 1:
        earlier_frame, earlier = history[-2]
        velocity = (box - earlier.box) / (last_frame - earlier_frame)
        box = box + velocity * min(gap, 2)
    overlap = box_iou(tuple(box), tuple(target))
    if overlap < 0.1:
        # Permit a short displacement for small boxes without any overlapping pixels.
        center_distance = np.linalg.norm((box[:2] + box[2:] - target[:2] - target[2:]) / 2)
        if gap != 1 or center_distance > 8:
            return 1000.0
    return 1.0 - overlap + 0.1 * (gap - 1)


def associate(tracks: list[list[tuple[int, Detection]]], frame: int, detections: list[Detection]) -> None:
    active = [track for track in tracks if frame - track[-1][0] <= 4]
    used = set()
    if active and detections:
        costs = np.array([[match_cost(track, frame, detection) for detection in detections] for track in active])
        rows, cols = linear_sum_assignment(np.where(costs <= 1, costs, 1000.0))
        for row, col in zip(rows, cols):
            if costs[row, col] <= 1:
                active[row].append((frame, detections[col]))
                used.add(col)
    tracks.extend([(frame, detection)] for index, detection in enumerate(detections) if index not in used)


def align_polygon(points: np.ndarray, previous: np.ndarray | None) -> np.ndarray:
    if previous is None or len(points) != len(previous):
        anchor = np.lexsort((points[:, 0], -points[:, 1]))[0]
        return np.roll(points, -anchor, axis=0)
    # A contour has no fixed start point. Choose the cyclic order closest to the previous frame.
    rotations = [np.roll(points, offset, axis=0) for offset in range(len(points))]
    return min(rotations, key=lambda polygon: np.square(polygon - previous).sum())


def write_xml(path: Path, size: tuple[int, int], count: int, sampled: set[int], schema: dict,
              tracks: list[list[tuple[int, Detection]]]) -> Counter:
    root = ET.Element("annotations")
    ET.SubElement(root, "version").text = "1.1"
    task = ET.SubElement(ET.SubElement(root, "meta"), "task")
    for name, value in {"id": 0, "size": count, "mode": "interpolation", "name": path.stem,
                        "start_frame": 0, "stop_frame": count - 1, "frame_filter": "", "flipped": "False"}.items():
        ET.SubElement(task, name).text = str(value)
    labels = ET.SubElement(task, "labels")
    for name, spec in schema.items():
        label_node = ET.SubElement(labels, "label")
        for field_name in ("name", "color", "type"):
            ET.SubElement(label_node, field_name).text = spec[field_name]
        attributes = ET.SubElement(label_node, "attributes")
        for attr_spec in spec["attributes"]:
            attribute = ET.SubElement(attributes, "attribute")
            for key in ("name", "mutable", "input_type", "default_value", "values"):
                value = attr_spec[key]
                ET.SubElement(attribute, key).text = "\n".join(value) if key == "values" else str(value)
    original_size = ET.SubElement(task, "original_size")
    ET.SubElement(original_size, "width").text = str(size[0])
    ET.SubElement(original_size, "height").text = str(size[1])

    counts = Counter()
    for track_id, observations in enumerate(tracks):
        label = observations[0][1].label
        spec = schema[label]
        tag = SHAPES[spec["type"]]
        track = ET.SubElement(root, "track", id=str(track_id), label=label, source="auto")
        attrs = {attribute["name"]: attribute["default_value"] for attribute in spec["attributes"]}
        if label == "lane":
            attrs["color"] = Counter(d.attributes["color"] for _, d in observations).most_common(1)[0][0]
        start, end = observations[0][0], observations[-1][0]
        points = None
        positions = {}
        colors = {}
        colors_by_detection = [detection.attributes.get("color", "unknown") for _, detection in observations]
        for offset, (index, detection) in enumerate(observations):
            points = align_polygon(detection.points, points) if tag == "polygon" else detection.points
            positions[index] = points
            # Keep a color proposal only when two consecutive observations agree.
            color = colors_by_detection[offset]
            if color in colors_by_detection[max(0, offset - 1) : offset] + colors_by_detection[offset + 1 : offset + 2]:
                colors[index] = color
        outside_at = min((index for index in sampled if index > end), default=count)
        for index in range(start, min(count, outside_at + 1)):
            outside = index == outside_at
            occluded = index in sampled and index not in positions and not outside
            previous = max(frame for frame in positions if frame <= index)
            points = positions[previous]
            if index not in positions and index < end:
                following = min(frame for frame in positions if frame > index)
                if len(points) == len(positions[following]):
                    weight = (index - previous) / (following - previous)
                    points = (1 - weight) * points + weight * positions[following]
            if label == "traffic_light" and not outside:
                attrs["color"] = colors.get(previous, "unknown") if not occluded else "unknown"
            shape = ET.SubElement(track, tag, frame=str(index), outside=str(int(outside)),
                                  occluded=str(int(occluded)), keyframe="1", z_order="0")
            if tag == "box":
                for key, coordinate in zip(("xtl", "ytl", "xbr", "ybr"), points.ravel()):
                    shape.set(key, f"{coordinate:.2f}")
            else:
                shape.set("points", ";".join(f"{x:.2f},{y:.2f}" for x, y in points))
            for name, value in attrs.items():
                ET.SubElement(shape, "attribute", name=name).text = value
        counts[label] += 1

    ET.indent(root)
    temporary = path.with_suffix(".xml.part")
    temporary.write_bytes(ET.tostring(root, encoding="utf-8", xml_declaration=True) + b"\n")
    temporary.replace(path)
    return counts


def run_clip(model: Mapillary | YOLOPipeline, row: dict, schema: dict, output_dir: Path, sample_every: int) -> None:
    clip_id = row["clip_id"]
    path = ROOT / "data" / "clips" / f"{clip_id}.mp4"
    size = (int(row["width"]), int(row["height"]))
    expected = int(row["num_frames"])
    sampled = set(range(0, expected, sample_every)) | {expected - 1}
    cap = cv2.VideoCapture(str(path))
    tracks: list[list[tuple[int, Detection]]] = []
    try:
        for index in range(expected):
            ok, frame = cap.read()
            if not ok or frame.shape[:2][::-1] != size:
                raise ValueError(f"{path}: cannot read frame {index} at {size[0]} × {size[1]}")
            if index in sampled:
                associate(tracks, index, model.predict(frame))
            if (index + 1) % 5 == 0:
                print(f"{clip_id}: processed {index + 1}/{expected} frames", flush=True)
        if cap.read()[0]:
            raise ValueError(f"{path}: more than {expected} frames in video")
    finally:
        cap.release()
    output_file = output_dir / f"{clip_id}.xml"
    counts = write_xml(output_file, size, expected, sampled, schema, tracks)
    print(f"{output_file.name}: {dict(counts)}", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clips", nargs="+", help="Clip IDs from data/manifest.csv (default: all)")
    parser.add_argument("--checkpoint", default=MODEL, help="Hugging Face checkpoint ID or local checkpoint path")
    parser.add_argument("--yolop", type=Path, help="Use the YOLOP ONNX road model")
    parser.add_argument("--detector", type=Path, help="Local Ultralytics weights for signs and signals, used with --yolop")
    parser.add_argument("--device", choices=("auto", "cpu", "cuda"), default="auto")
    parser.add_argument("--short-edge", type=int, default=416, help="Inference size before padding")
    parser.add_argument("--sample-every", type=int, choices=(1, 2, 3), default=3,
                        help="Infer every Nth video frame and interpolate estimates in between")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "submission" / "prelabels")
    args = parser.parse_args()
    with (ROOT / "data" / "manifest.csv").open(newline="", encoding="utf-8-sig") as stream:
        manifest = {row["clip_id"]: row for row in csv.DictReader(stream)}
    selected = args.clips or list(manifest)
    if any(clip not in manifest for clip in selected):
        parser.error(f"Unknown clip ID(s): {', '.join(sorted(set(selected) - manifest.keys()))}")
    if args.short_edge < 128:
        parser.error("--short-edge must be at least 128")
    if bool(args.yolop) != bool(args.detector):
        parser.error("--yolop and --detector must be supplied together")
    if args.yolop and (not args.yolop.is_file() or not args.detector.is_file()):
        parser.error("Provide the paths of two local weights files for the YOLO pipeline")
    labels = json.loads((ROOT / "submission" / "cvat_labels.json").read_text(encoding="utf-8"))
    schema = {spec["name"]: spec for spec in labels}
    args.output_dir.mkdir(parents=True, exist_ok=True)
    if args.yolop:
        model = YOLOPipeline(args.yolop, args.detector, args.device)
        print(f"YOLOP on CPU + {args.detector.name} on {model.device}", flush=True)
    else:
        model = Mapillary(args.checkpoint, args.short_edge, args.device)
        print(f"{MODEL} on {model.device} (short edge {args.short_edge})", flush=True)
    for clip in selected:
        run_clip(model, manifest[clip], schema, args.output_dir, args.sample_every)


if __name__ == "__main__":
    main()
