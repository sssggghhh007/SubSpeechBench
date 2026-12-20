"""SubSpeechBench 2.0: score JSONL predictions against rebuilt references. No network or models."""

import argparse
import collections
import json
import math
import unicodedata
from functools import lru_cache
from pathlib import Path
from importlib.metadata import version
from opencc import OpenCC

if version("opencc-python-reimplemented") != "0.1.7":
    raise RuntimeError("Use opencc-python-reimplemented==0.1.7 in a clean environment")
convert = OpenCC("tw2s").convert


@lru_cache(maxsize=65536)
def normalize(s, chinese):
    s = "".join(c for c in unicodedata.normalize("NFKC", s).casefold() if c.isalnum())
    return convert(s) if chinese else s


def read(path):
    with path.open(encoding="utf-8-sig") as f:
        return [json.loads(line) for line in f if line.strip()]


def distance(a, b):
    if a == b:
        return 0
    if len(a) > len(b):
        a, b = b, a
    if not a:
        return len(b)
    # Myers bit-parallel Levenshtein
    masks = collections.defaultdict(int)
    for n, x in enumerate(a):
        masks[x] |= 1 << n
    high = 1 << (len(a) - 1)
    score = len(a)
    pos = -1
    neg = 0
    for x in b:
        eq = masks[x]
        xv = eq | neg
        xh = (((eq & pos) + pos) ^ pos) | eq
        ph = neg | ~(xh | pos)
        mh = pos & xh
        score += int(bool(ph & high)) - int(bool(mh & high))
        ph = (ph << 1) | 1
        mh <<= 1
        pos = mh | ~(xv | ph)
        neg = xv & ph
    return score


def align(a, b):
    # maximum cardinality then summed IoU, monotonic one-to-one; no text used
    prev = [(0, 0.0)] * (len(b) + 1)
    ops = []
    for r in a:
        cur = [(0, 0.0)]
        op = [0]
        for j, p in enumerate(b, 1):
            overlap = min(p["end"], r["end"]) - max(p["start"], r["start"])
            iou = overlap / (max(p["end"], r["end"]) - min(p["start"], r["start"]))
            choices = [prev[j], cur[-1]]
            if iou + 1e-9 >= 0.5:
                choices.append((1 + prev[j - 1][0], prev[j - 1][1] + iou))
            k = max(range(len(choices)), key=choices.__getitem__)
            op.append(k)
            cur.append(choices[k])
        ops.append(op)
        prev = cur
    i, j = len(a), len(b)
    out = {}
    while i and j:
        k = ops[i - 1][j]
        if k == 2:
            out[i - 1] = j - 1
        if k != 1:
            i -= 1
        if k != 0:
            j -= 1
    return out


def shrink(t, gaps):
    return t - sum(max(0, min(t, b) - a) for a, b in gaps)


def compute(refs, gaps, prediction, pairs, norm):
    def remove_gaps(a, b):
        return dict(start=shrink(a, gaps), end=shrink(b, gaps))

    a = [remove_gaps(x["start_ms"], x["end_ms"]) for x in refs]
    assert all(x["start"] < x["end"] for x in a)
    preds = []
    for idx, p in sorted(enumerate(prediction), key=lambda pair: pair[1]["start"]):
        s, e = round(p["start"] * 1000, 5), round(p["end"] * 1000, 5)
        if not (0 <= s <= e and math.isfinite(e)):
            raise ValueError("Invalid timestamps")
        q = remove_gaps(s, e)
        if q["end"] > q["start"] or s == e:
            preds.append(dict(q, text=p["text"], s=s, e=e, idx=idx))
    matched = align(a, preds)
    used = set(matched.values())
    counts = collections.Counter()
    if pairs is not None:
        pairs.update({p["idx"]: None for p in preds})
        pairs.update({preds[j]["idx"]: i for i, j in matched.items()})
    for i, r in enumerate(refs):
        p = preds[matched[i]] if i in matched else None
        x = norm("".join(r["lines"]))
        y = norm(p["text"]) if p else ""
        eq = bool(p and x == y)
        multi = len(r["lines"]) > 1
        start_ok = bool(p and abs(p["s"] - r["start_ms"]) <= 100.00001)
        end_ok = bool(p and abs(p["e"] - r["end_ms"]) <= 100.00001)
        ontime = start_ok and end_ok
        fmt = bool(
            p
            and [norm(s) for s in p["text"].replace("｜", "\n").splitlines()]
            == [norm(s) for s in r["lines"]]
        )
        counts.update(
            cues=1,
            chars=len(x),
            edits=distance(x, y),
            exact=int(eq),
            matched=int(p is not None),
            multi=int(multi),
            multi_exact=int(multi and eq),
            multiline_layout=int(multi and fmt),
            timed=int(r["timing_score"]),
            start100=int(r["timing_score"] and start_ok),
            end100=int(r["timing_score"] and end_ok),
            time100=int(r["timing_score"] and ontime),
            joint=int(r["timing_score"] and eq and ontime),
        )
    counts.update(
        unmatched=len(preds) - len(used),
        ignored=len(prediction) - len(preds),
        extra_chars=sum(
            len(norm(p["text"])) for j, p in enumerate(preds) if j not in used
        ),
    )
    counts.update(
        transcript_edits=distance(
            "".join(norm("".join(r["lines"])) for r in refs),
            "".join(norm(p["text"]) for p in preds),
        )
    )
    return counts


def matched_chars(x, y):
    if x == y:
        return len(x)
    if not x or not y:
        return 0
    # A unit of edit cost outweighs every possible difference in exact hits.
    w = min(len(x), len(y)) + 1
    row = [i * w for i in range(len(y) + 1)]
    for i, xx in enumerate(x, 1):
        left = row[0]
        row[0] = i * w
        for j, yy in enumerate(y, 1):
            z = min(left + (-1 if xx == yy else w), row[j - 1] + w, row[j] + w)
            left, row[j] = row[j], z
    hits = (-row[-1]) % w
    assert row[-1] + hits == distance(x, y) * w
    return hits


def evaluate(k, lang, refs, gaps, pred):
    def norm(s):
        return normalize(s, lang in ("zh-Hans", "zh-Hant"))

    pairs = {}
    c = compute(refs, gaps, pred, pairs, norm)
    c["missing"] = c["cues"] - c["matched"]
    c["outputs"] = len(pairs)
    c["output_chars"] = sum(len(norm(pred[j]["text"])) for j in pairs)
    c["hits"] = sum(
        matched_chars(norm("".join(refs[i]["lines"])), norm(pred[j]["text"]))
        for j, i in pairs.items()
        if i is not None
    )
    assert (
        c["exact"] <= c["matched"] <= c["cues"]
        and c["hits"] <= min(c["chars"], c["output_chars"])
        and c["outputs"] == c["matched"] + c["unmatched"]
        and c["outputs"] + c["ignored"] == len(pred)
    )
    c["insertions"] = c["edits"] + c["extra_chars"] - c["chars"] + c["hits"]
    c["deletions"] = c["chars"] - c["output_chars"] + c["insertions"]
    c["substitutions"] = c["output_chars"] - c["hits"] - c["insertions"]
    assert min(c.values()) >= 0
    return c


def summary(counts):
    c = collections.Counter()
    for row in counts:
        c.update(row)

    def div(a, b):
        return round(a / b, 7) if b else None

    return dict(
        counts=dict(c),
        exact=div(c["exact"], c["cues"]),
        loss=div(c["missing"], c["cues"]),
        cp=div(c["hits"], c["output_chars"]),
        cr=div(c["hits"], c["chars"]),
        cf=div(2 * c["hits"], c["chars"] + c["output_chars"]),
        precision=div(c["matched"], c["outputs"]),
        recall=div(c["matched"], c["cues"]),
        f1=div(2 * c["matched"], c["outputs"] + c["cues"]),
        cfound=div(c["exact"], c["matched"]),
        aligned_cer=div(c["edits"], c["chars"]),
        transcript_cer=div(c["transcript_edits"], c["chars"]),
        start100=div(c["start100"], c["timed"]),
        end100=div(c["end100"], c["timed"]),
        time100=div(c["time100"], c["timed"]),
        joint100=div(c["joint"], c["timed"]),
        multi_exact=div(c["multi_exact"], c["multi"]),
        line_layout=div(c["multiline_layout"], c["multi"]),
    )


def run(rebuilt, predictions):
    manifest = read(Path(__file__).with_name("manifest.jsonl"))
    refs = collections.defaultdict(list)
    gaps = collections.defaultdict(list)
    for x in read(rebuilt / "reference/all.jsonl"):
        refs[x["video_id"]].append(x)
    for x in read(rebuilt / "reference/ignore.jsonl"):
        gaps[x["video_id"]].append((x["start_ms"], x["end_ms"]))
    ids = {m["video_id"] for m in manifest}
    if (
        len(ids) != 29
        or set(refs) != ids
        or sum(map(len, gaps.values())) != 12
        or not set(gaps) <= ids
    ):
        raise ValueError("Expected the unmodified 29-video benchmark")
    files = {f.stem for f in predictions.glob("*.jsonl")}
    if files != ids:
        raise ValueError(
            f"Provide one JSONL per video. Missing: {ids - files}; unexpected: {files - ids}"
        )
    out = {}
    groups = collections.defaultdict(list)
    for m in manifest:
        k, lang = m["video_id"], m["lang"]
        ref = sorted(refs[k], key=lambda x: (x["start_ms"], x["end_ms"]))
        pred = read(predictions / (k + ".jsonl"))
        for p in pred:
            if not isinstance(p["text"], str) or not all(
                type(p[z]) in (int, float) for z in ("start", "end")
            ):
                raise ValueError("Invalid row: " + k)
        c = evaluate(k, lang, ref, sorted(gaps[k]), pred)
        if any(c[field] != m[field] for field in ("cues", "timed", "multi", "chars")):
            raise ValueError("Reference version mismatch: " + k)
        groups[lang].append(c)
        out[k] = summary([c])
    return dict(
        all=summary([x for v in groups.values() for x in v]),
        by_language={k: summary(v) for k, v in groups.items()},
        videos=out,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("rebuilt", "predictions", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    results = run(args.rebuilt, args.predictions)
    with args.output.open("x", encoding="utf8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(json.dumps(results["all"], indent=2))
