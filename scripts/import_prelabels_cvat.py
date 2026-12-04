"""Load the Day 20 clips and their pre-labels into an existing local CVAT project."""

from __future__ import annotations

import argparse
import csv
import getpass
import json
import logging
import sys
from dataclasses import dataclass
from pathlib import Path
from xml.etree import ElementTree

from cvat_sdk import Client, Config, models
from cvat_sdk.api_client.exceptions import ApiException
from cvat_sdk.core.exceptions import BackgroundRequestException
from cvat_sdk.core.proxies.projects import Project
from cvat_sdk.core.proxies.tasks import Task


ROOT = Path(__file__).resolve().parents[1]
CVAT_URL = "http://localhost:8080"
IMPORT_FORMAT = "CVAT 1.1"


@dataclass(frozen=True)
class Clip:
    name: str
    video: Path
    annotations: Path
    frame_count: int
    size: tuple[int, int]
    tracks: int


def read_clips() -> list[Clip]:
    with (ROOT / "data/manifest.csv").open(newline="", encoding="utf-8-sig") as stream:
        rows = list(csv.DictReader(stream))
    clips = []
    for row in rows:
        name = row["clip_id"]
        video = ROOT / "data/clips" / f"{name}.mp4"
        xml = ROOT / "submission/prelabels" / f"{name}.xml"
        if not video.is_file() or not xml.is_file():
            raise FileNotFoundError(f"Missing MP4 or XML for {name}")
        root = ElementTree.parse(xml).getroot()
        width, height = int(row["width"]), int(row["height"])
        frames = int(row["num_frames"])
        track_count = len(root.findall("track"))
        meta = root.find("meta/task")
        if (
            root.findtext("version") != "1.1" or meta is None
            or meta.findtext("size") != str(frames)
            or meta.findtext("original_size/width") != str(width)
            or meta.findtext("original_size/height") != str(height)
            or track_count == 0
        ):
            raise ValueError(f"{xml.name} does not match the clip manifest")
        clips.append(Clip(name, video, xml, frames, (width, height), track_count))
    return clips


def verify_labels(project: Project) -> None:
    schema = json.loads((ROOT / "submission/cvat_labels.json").read_text(encoding="utf-8"))
    labels = {label.name: label.to_dict() for label in project.get_labels()}
    if set(labels) != {entry["name"] for entry in schema}:
        raise ValueError(f"Project {project.id} does not have the Road v2.0 label set")
    for entry in schema:
        label = labels[entry["name"]]
        attributes = {attr["name"]: attr for attr in label["attributes"]}
        if label["type"] != entry["type"] or attributes.keys() != {a["name"] for a in entry["attributes"]}:
            raise ValueError(f"Project {project.id} has a different schema for {entry['name']}")
        for attr in entry["attributes"]:
            actual = attributes[attr["name"]]
            if any(actual.get(key) != value for key, value in attr.items()):
                raise ValueError(f"Project {project.id} has different values for {entry['name']}.{attr['name']}")


def validate_media(task: Task, clip: Clip) -> None:
    meta = task.get_meta()
    if (
        meta.size != clip.frame_count or meta.start_frame != 0
        or meta.stop_frame != clip.frame_count - 1
        or meta.frame_filter not in ("", "step=1")
        or not meta.frames or any((frame.width, frame.height) != clip.size for frame in meta.frames)
    ):
        raise ValueError(f"{clip.name}: the media in task {task.id} does not match the clip manifest")


def prepare_media(client: Client, project: Project, clip: Clip, task: Task | None,
                  resume_id: int | None, log: logging.Logger) -> Task:
    if task is not None and task.size:
        return task
    resources = [clip.video]
    spec = models.TaskWriteRequest(name=clip.name, project_id=project.id, segment_size=clip.frame_count)
    if task is None:
        task = client.tasks.create(spec)
    elif task.id == resume_id:
        resources = []
        log.info("Resuming task %s with its uploaded source file", task.id)
    else:
        raise ValueError(f"{clip.name}: task {task.id} has no frames. Check its upload before resuming.")

    params = {"frame_step": 1, "image_quality": 95, "use_cache": True, "use_zip_chunks": True}
    try:
        task.upload_data(resources, params=params)
    except BackgroundRequestException as error:
        if "Cache timestamp mismatch" not in str(error) or task.fetch().size:
            raise
        frames = sorted((ROOT / "data/frames" / clip.name).glob("frame_*.jpg"))
        if len(frames) != clip.frame_count:
            raise ValueError(f"{clip.name}: cannot find its full frame sequence") from error
        log.info("The video preview failed for %s. Retrying with its JPG frames.", clip.name)
        task.update(models.PatchedTaskWriteRequest(name=f"{clip.name} - MP4 upload failed ({task.id})"))
        task = client.tasks.create(spec)
        task.upload_data(frames, params=params)
    return task


def import_clips(client: Client, project: Project, clips: list[Clip], resume_id: int | None,
                 log: logging.Logger) -> None:
    verify_labels(project)
    formats, _ = client.api_client.server_api.retrieve_annotation_formats()
    if not any(item.name == IMPORT_FORMAT and item.enabled for item in formats.importers):
        raise ValueError(f"The local server does not support {IMPORT_FORMAT}")

    names = {clip.name for clip in clips}
    existing = {}
    for task in project.get_tasks():
        if task.name not in names:
            continue
        if task.name in existing:
            raise ValueError(f"Project {project.id} contains duplicate tasks named {task.name}")
        existing[task.name] = task

    for index, clip in enumerate(clips, start=1):
        log.info("[%s/%s] %s", index, len(clips), clip.name)
        task = prepare_media(client, project, clip, existing.get(clip.name), resume_id, log)
        validate_media(task, clip)
        annotations = task.get_annotations()
        if annotations.tracks or annotations.shapes or annotations.tags:
            log.info("Kept existing %s (%d tracks), task %s", clip.name, len(annotations.tracks), task.id)
            continue

        task.import_annotations(IMPORT_FORMAT, clip.annotations, import_mode="append")
        count = len(task.get_annotations().tracks)
        if count < clip.tracks:
            raise ValueError(f"{clip.name}: CVAT returned {count} tracks, expected {clip.tracks}")
        log.info("Imported %s (%d tracks), task %s", clip.name, count, task.id)

    log.info("Complete. Project: %s/projects/%s", CVAT_URL, project.id)


def sign_in(client: Client, user: str, log: logging.Logger) -> None:
    if not sys.stdin.isatty():
        raise RuntimeError("Open an interactive terminal to enter the CVAT password.")
    for attempt in range(2):
        try:
            client.login((user, getpass.getpass(f"CVAT local password for {user}: ")))
            log.info("Signed in to CVAT local.")
            return
        except ApiException as error:
            if error.status not in (400, 401):
                raise
            log.warning("CVAT rejected the login for %s (HTTP %s).", user, error.status)
            if attempt == 0:
                log.info("Enter the same password you use at http://localhost:8080/auth/login.")
    raise RuntimeError("CVAT did not accept the credentials.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-id", type=int, required=True)
    parser.add_argument("--username")
    parser.add_argument("--log-file", type=Path)
    parser.add_argument("--resume-task", type=int, help="Retry an empty task with its already uploaded file")
    args = parser.parse_args()

    handlers = [logging.StreamHandler()]
    if args.log_file is not None:
        handlers.append(logging.FileHandler(args.log_file, mode="w", encoding="utf-8"))
    logging.basicConfig(level=logging.INFO, format="%(message)s", handlers=handlers)
    log = logging.getLogger("cvat_prelabels")

    try:
        clips = read_clips()
        with Client(CVAT_URL, config=Config(status_check_period=1)) as client:
            user = args.username or input("CVAT local username: ").strip()
            sign_in(client, user, log)
            project = client.projects.retrieve(args.project_id)
            import_clips(client, project, clips, args.resume_task, log)
    except ApiException as error:
        log.error("CVAT returned HTTP %s (%s).", error.status, error.reason)
        raise SystemExit(1) from None
    except (BackgroundRequestException, OSError, RuntimeError, ValueError) as error:
        log.error("%s", error)
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
