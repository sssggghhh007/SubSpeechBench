# SubSpeechBench 2.0 | Check line breaks separately from text

[Hugging Face benchmark kit](https://huggingface.co/datasets/sssggghhh/SubSpeechBench) · Browse the source index and compare 145 per-video results.

A player can display all the right words while losing the original line break. We track both outcomes in [SubSpeechBench 2.0](https://github.com/sssggghhh007/SubSpeechBench). This note shows how to audit the size of the layout evaluation using just the repository and how to design a minimal test for your subtitle exporter.

## Count the cues eligible for layout scoring

The benchmark covers 29 full videos across four written languages. Of the 8,442 reference cues, **1,063 have multiple lines**. All of those occur in the English and German groups. The 6,698 references eligible for timing checks answer a different question. Use the multiline count when interpreting layout scores.

| Subtitle group | Multiline cues | All cues | Multiline share |
|---|---:|---:|---:|
| English | 395 | 585 | 67.52% |
| German | 668 | 1,070 | 62.43% |
| Chinese and Korean combined | 0 | 6,787 | 0.00% |
| Total | 1,063 | 8,442 | 12.59% |

The last percentage comes from (395 + 668) ÷ 8,442. A group with zero multiline references offers no evidence about layout accuracy in that language.

Run this Python snippet from the repository root with the [public manifest](https://github.com/sssggghhh007/SubSpeechBench/blob/HEAD/manifest.jsonl). Record the revision with `git rev-parse HEAD`.

```python
import json
from collections import Counter
from pathlib import Path

rows = [json.loads(line) for line in
        Path("manifest.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
counts = Counter()
for row in rows:
    counts[row["lang"]] += row["multi"]
print(len(rows), sum(r["cues"] for r in rows), sum(counts.values()))
print(sorted(counts.items()))
```

Expect `29 8442 1063` on the first line. On the second, check for `en` at 395, `de` at 668 and the remaining groups at zero.

## Test an exporter with invented text

Assume one matched reference and identical timestamps. Use `Take the\nnext train` as the reference, with `\n` representing a newline in JSON.

| Predicted text | Normalized text matches | Line layout matches |
|---|---|---|
| `Take the\nnext train` | Yes | Yes |
| `Take\nthe next train` | Yes | No |
| `Take the next train` | Yes | No |

These are hand-worked cases. The [scorer](https://github.com/sssggghhh007/SubSpeechBench/blob/HEAD/score.py) reports `multi_exact` for joined text and `line_layout` for agreement line by line. If your exporter drops newlines, inspect the JSONL before investigating recognition errors.

## Reproduction and feedback

We distribute neither third-party video nor subtitle tracks. [Apache-2.0 covers our code and original evaluation materials](https://github.com/sssggghhh007/SubSpeechBench/blob/HEAD/NOTICE.md). Obtain authorized originals and follow the [rebuild guide](https://github.com/sssggghhh007/SubSpeechBench/tree/HEAD/rebuild) to score your own predictions. Published results describe one specific test configuration per entry and do not represent official upstream scores. The release omits per-cue predictions from those runs.

For a [reproducible report](https://github.com/sssggghhh007/SubSpeechBench/issues), include your revision, exporter version, invented reference and prediction, expected checks and observed checks. Omit original media, screenshots and subtitle text.
