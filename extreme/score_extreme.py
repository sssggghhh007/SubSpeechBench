"""Score SubSpeechBench Extreme predictions with the original 2.0 metrics."""

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

TRACK = "extreme-v2"
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
from score import evaluate, read, summary  # noqa: E402
from build import check_refs  # noqa: E402


def check_ids(label, actual, required, allowed=None):
    actual = set(actual)
    missing = sorted(required - actual)
    unexpected = sorted(actual - (required if allowed is None else allowed))
    if missing or unexpected:
        raise ValueError(
            f"{label}: missing IDs: {missing}; unexpected IDs: {unexpected}"
        )


def unique_ids(label, ids):
    if any(not isinstance(k, str) or not k for k in ids):
        raise ValueError(f"{label}: expected nonempty string video IDs")
    if len(set(ids)) != len(ids):
        raise ValueError(f"{label}: duplicate video IDs")
    return set(ids)


def track_ids(path):
    with path.open(encoding="utf-8-sig") as f:
        data = json.load(f)
    if (
        not isinstance(data, dict)
        or data.get("track") != TRACK
        or not isinstance(data.get("ids"), list)
        or not data["ids"]
    ):
        raise ValueError(f"{path}: expected {TRACK} and a nonempty list of IDs")
    unique_ids(path, data["ids"])
    return data["ids"]


def grouped_rows(path):
    groups = defaultdict(list)
    for row in read_rows(path):
        if not isinstance(row.get("video_id"), str) or not row["video_id"]:
            raise ValueError(f"{path}: invalid or missing video_id")
        groups[row["video_id"]].append(row)
    return groups


def read_rows(path):
    try:
        rows = read(path)
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"{path}: {exc}") from exc
    if any(not isinstance(row, dict) for row in rows):
        raise ValueError(f"{path}: expected a JSON object per nonblank line")
    return rows


def prediction_paths(path, label, selected, allowed):
    if not path.is_dir():
        raise ValueError(f"{label}: not a directory: {path}")
    files = {f.stem: f for f in path.glob("*.jsonl") if f.is_file()}
    check_ids(label, files, selected, allowed)
    return files


def score_video(path, manifest, refs, gaps):
    pred = read_rows(path)
    for n, row in enumerate(pred, 1):
        if not isinstance(row.get("text"), str) or not all(
            type(row.get(k)) in (int, float) for k in ("start", "end")
        ):
            raise ValueError(f"{path}: invalid prediction row {n}")
    k, lang = manifest["video_id"], manifest["lang"]
    try:
        counts = evaluate(k, lang, refs, gaps, pred)
    except (AssertionError, ValueError, OverflowError) as exc:
        raise ValueError(
            f"{path}: {exc or 'invalid reference or prediction data'}"
        ) from exc
    if any(
        counts[field] != manifest[field]
        for field in ("cues", "timed", "multi", "chars")
    ):
        raise ValueError(
            f"{k}: reference version mismatch with the original 2.0 manifest"
        )
    return counts


def summarize(ids, manifest, by_video):
    groups = defaultdict(list)
    for k in ids:
        groups[manifest[k]["lang"]].append(by_video[k])
    return dict(
        all=summary(by_video.values()),
        by_language={lang: summary(rows) for lang, rows in groups.items()},
        videos={k: summary([by_video[k]]) for k in ids},
    )


def metric_delta(extreme, clean):
    return {
        key: None
        if value is None or clean[key] is None
        else round(value - clean[key], 7)
        for key, value in extreme.items()
        if key != "counts"
    }


def run(built, predictions, clean_predictions=None):
    ids = track_ids(HERE / "selection.json")
    selected = set(ids)
    manifest_path = ROOT / "manifest.jsonl"
    manifest_rows = read_rows(manifest_path)
    known = unique_ids(manifest_path, [row.get("video_id") for row in manifest_rows])
    if len(known) != 29 or not selected < known:
        raise ValueError(
            "Extreme selection must be a proper subset of the 29-video 2.0 manifest"
        )
    manifest = {row["video_id"]: row for row in manifest_rows}

    complete = built / "COMPLETE.json"
    check_ids(complete, track_ids(complete), selected)
    input_path = built / "inputs.jsonl"
    inputs = read_rows(input_path)
    check_ids(
        input_path,
        unique_ids(input_path, [row.get("video_id") for row in inputs]),
        selected,
    )
    if any(
        not isinstance(row.get("file"), str) or not row["file"].strip()
        for row in inputs
    ):
        raise ValueError(f"{input_path}: missing or invalid input file path")

    ref_path = built / "reference/all.jsonl"
    ignore_path = built / "reference/ignore.jsonl"
    refs = grouped_rows(ref_path)
    gaps = grouped_rows(ignore_path)
    check_ids(ref_path, refs, selected)
    check_ids(ignore_path, gaps, set(), selected)
    check_refs([row for k in ids for row in refs[k]], [row for k in ids for row in gaps[k]])

    extreme_files = prediction_paths(predictions, "Extreme predictions", selected, selected)
    clean_files = (
        prediction_paths(clean_predictions, "Clean predictions", selected, known)
        if clean_predictions is not None
        else None
    )
    if clean_predictions is not None and predictions.samefile(clean_predictions):
        raise ValueError("Extreme and clean predictions must be in separate directories")

    extreme_counts = {}
    clean_counts = {}
    for k in ids:
        ref = sorted(refs[k], key=lambda row: (row["start_ms"], row["end_ms"]))
        skip = sorted((row["start_ms"], row["end_ms"]) for row in gaps[k])
        extreme_counts[k] = score_video(extreme_files[k], manifest[k], ref, skip)
        if clean_files is not None:
            clean_counts[k] = score_video(clean_files[k], manifest[k], ref, skip)

    extreme = summarize(ids, manifest, extreme_counts)
    results = dict(track=TRACK, ids=ids, **extreme)
    if clean_files is not None:
        clean = summarize(ids, manifest, clean_counts)
        results["comparison"] = dict(
            clean=clean,
            extreme_minus_clean=dict(
                all=metric_delta(extreme["all"], clean["all"]),
                by_language={
                    lang: metric_delta(row, clean["by_language"][lang])
                    for lang, row in extreme["by_language"].items()
                },
                videos={
                    k: metric_delta(extreme["videos"][k], clean["videos"][k]) for k in ids
                },
            ),
        )
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("built", type=Path, help="completed Extreme build directory")
    parser.add_argument(
        "predictions", type=Path, help="one JSONL per selected Extreme video"
    )
    parser.add_argument("report", type=Path, help="output JSON path (must not exist)")
    parser.add_argument(
        "--clean-predictions",
        type=Path,
        help="optional predictions on the clean originals",
    )
    args = parser.parse_args()
    try:
        results = run(args.built, args.predictions, args.clean_predictions)
        with args.report.open("x", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
            f.write("\n")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f"{parser.prog}: {exc}\n")
    print(json.dumps(results["all"], indent=2))


if __name__ == "__main__":
    main()
