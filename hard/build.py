"""Build Hard v1 locally from a verified SubSpeechBench 2.0 reconstruction."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

import degrade
import overlays

HERE = Path(__file__).resolve().parent
TRACK = "hard-v1"
REF_SHA = "4c9180aa83871a991885e49da322c2dcb7e120d673b1879a7631970dc0bfcc7d"


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def rows(path):
    return [json.loads(line) for line in path.read_bytes().splitlines() if line.strip()]


def dump(path, data):
    with path.open("x", encoding="utf8", newline="\n") as f:
        for obj in data:
            print(json.dumps(obj, ensure_ascii=False), file=f)


def check_refs(labels, ignored):
    def canonical(records):
        return sorted([[r["video_id"], r["start_ms"], r["end_ms"],
                        r.get("lines"), r.get("timing_score")] for r in records])
    payload = json.dumps([canonical(labels), canonical(ignored)], sort_keys=True)
    if hashlib.sha256(payload.encode()).hexdigest() != REF_SHA:
        raise ValueError("Reference mismatch: rebuild from verified 2.0 sources")


def probe(path, stream):
    fields = "pts_time,data_hash" if stream == "a" else "pts_time"
    args = ["ffprobe", "-v", "error", "-select_streams", stream + ":0",
            "-show_packets", "-show_entries", "packet=" + fields, "-of", "json"]
    if stream == "a":
        args += ["-show_data_hash", "sha256"]
    packets = json.loads(subprocess.check_output([*args, str(path)]))["packets"]
    pts = [round(float(p["pts_time"]) * 1_000_000) for p in packets]
    if not pts:
        raise ValueError(f"No {stream} packets: {path}")
    if stream == "v":
        return sorted(pts), None  # Presentation order, not B-frame decode order.
    digest = hashlib.sha256()
    for p in packets:
        digest.update(p["data_hash"].encode("ascii"))
    return pts, digest.hexdigest()


def verify(src, dest):
    stats = {}
    for stream in ("v", "a"):
        a, before = probe(src, stream)
        b, after = probe(dest, stream)
        if len(a) != len(b) or before != after:
            raise ValueError(f"{dest.name}: {stream} packet count or sound changed: {len(a)} -> {len(b)}")
        drift = max(abs(x - y) for x, y in zip(a, b))
        if drift > 1000:
            raise ValueError(f"{dest.name}: {stream} PTS changed by {drift} us")
        stats[stream] = dict(packets=len(b), max_pts_error_us=drift, start_us=b[0])
    stats["audio_payload_sha256"] = after
    return stats


def command(src, dest, row):
    w, h = map(int, row["resolution"].split("x"))
    seed = int(row["video_sha256"][:7], 16)
    oh = min(900, h)
    ow = 2 * ((w * oh + h) // (2 * h))
    chain = degrade.filters(w, h, seed) + overlays.filters(ow, oh, seed)
    return ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-n", "-copyts",
            "-filter_threads", "2", "-threads", "4", "-i", str(src),
            "-map", "0:v:0", "-map", "0:a:0", "-map_metadata", "-1",
            "-map_chapters", "-1", "-vf", ",".join(chain),
            "-c:v", "libx264", "-preset", "veryfast", "-threads:v", "4",
            "-crf", "28", "-pix_fmt", "yuv420p", "-fps_mode:v", "passthrough",
            "-enc_time_base:v", "1/1000", "-c:a", "copy", "-avoid_negative_ts",
            "disabled", "-fflags", "+bitexact", str(dest)]


def build(base, out, resume):
    selection = json.loads((HERE / "selection.json").read_bytes())
    ids = selection["ids"]
    if selection["track"] != TRACK or len(set(ids)) != len(ids):
        raise ValueError("Invalid selection")
    manifest = {r["video_id"]: r for r in rows(HERE.parent / "manifest.jsonl")}
    sources = rows(base / "inputs.jsonl")
    files = {r["video_id"]: Path(r["file"]).resolve(strict=True) for r in sources}
    if len(sources) != 29 or set(files) != set(manifest):
        raise ValueError("Expected the original 29 inputs")
    ref = base / "reference"
    labels, ignored = [[r for r in rows(ref / name) if r["video_id"] in ids]
                       for name in ("all.jsonl", "ignore.jsonl")]
    check_refs(labels, ignored)
    version = subprocess.check_output(["ffmpeg", "-version"]).decode().splitlines()[0]
    job = dict(track=TRACK, ids=ids, ffmpeg=version, phases=degrade.PHASES,
               slot=degrade.SLOT, reference=REF_SHA,
               recipe={f: sha(HERE / f) for f in ("degrade.py", "overlays.py", "build.py", "selection.json")})
    signature = json.dumps(job, sort_keys=True)
    state = out / "job.json"
    if out.exists():
        if not resume or not state.is_file() or state.read_text(encoding="utf8") != signature:
            raise ValueError("Use a new output directory or --resume with the exact same recipe")
    else:
        out.mkdir(parents=True)
        with state.open("x", encoding="utf8") as f:
            f.write(signature)
    dest = out / "video"
    log = out / "verified"
    for d in (dest, log):
        d.mkdir(exist_ok=True)
    inputs = []
    for idx, k in enumerate(ids, 1):
        src = files[k]
        info = manifest[k]
        final, record = dest / (k + ".mkv"), log / (k + ".json")
        print(f"[{idx}/{len(ids)}] {k} {info['lang']}", flush=True)
        if sha(src) != info["video_sha256"]:
            raise ValueError(f"Source checksum mismatch: {k}")
        inputs.append(dict(video_id=k, file=str(final)))
        if record.exists():
            old = json.loads(record.read_bytes())
            if old["sha256"] != sha(final) or old["original"] != info["video_sha256"]:
                raise ValueError(f"Output changed: {k}")
            continue
        if final.exists():
            raise FileExistsError(f"Untracked file: {final}")
        with tempfile.TemporaryDirectory(dir=out) as tmp:
            stage = Path(tmp) / final.name
            subprocess.run(command(src, stage, info), check=True)
            result = verify(src, stage)
            result.update(video_id=k, sha256=sha(stage), original=info["video_sha256"])
            temp_record = Path(tmp) / record.name
            dump(temp_record, [result])
            stage.rename(final)
            temp_record.rename(record)
        print(f"Verified {k}: {result['v']['packets']} frames; audio payloads match", flush=True)
    if (out / "COMPLETE.json").exists():
        check_refs(rows(out / "reference/all.jsonl"), rows(out / "reference/ignore.jsonl"))
        if rows(out / "inputs.jsonl") != inputs:
            raise ValueError("Input paths changed")
        return
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        tmp = Path(tmp)
        target = tmp / "reference"
        target.mkdir()
        for k in ids:
            dump(target / (k + ".jsonl"), [r for r in labels if r["video_id"] == k])
        dump(target / "all.jsonl", labels)
        dump(target / "ignore.jsonl", ignored)
        dump(tmp / "inputs.jsonl", inputs)
        dump(tmp / "COMPLETE.json", [dict(track=TRACK, ids=ids, cues=len(labels),
                                         duration_ms=sum(manifest[k]["duration_ms"] for k in ids))])
        for name in ("reference", "inputs.jsonl", "COMPLETE.json"):
            (tmp / name).rename(out / name)
    print("Hard v1 complete:", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("rebuilt", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--resume", action="store_true", help="Reuse verified videos from the same build")
    args = ap.parse_args()
    build(args.rebuilt.resolve(), args.output.resolve(), args.resume)
