# SubSpeechBench 2.0 · Evaluation report

[English home](README.en.md) · [中文](REPORT.md) · [Metrics](#metrics) · [Extreme results](extreme/README.en.md) · [Audio Hour](audio/README.en.md)

## Original videos

All five configurations attempted the same 29 full videos. The reference contains 8,442 cues, 139,292 normalized characters, 6,698 cues eligible for timing and 1,063 multiline cues. Results below use the original resolution, without added visual interference.

| System | Exact ↑ | Miss ↓ | Char. P ↑ | Char. R ↑ | Both ±100 ms ↑ | Joint ↑ | RTF ↓ | Speed ↑ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| SubSpeechFlow-Lite | 96.07% | 1.67% | 92.00% | 97.55% | 90.67% | 88.97% | 0.100 | 10.03× |
| SubSpeechFlow | 90.23% | 3.21% | 93.77% | 96.92% | 93.86% | 87.74% | 0.312 | 3.20× |
| FlowOCR | 81.39% | 15.06% | 93.90% | 87.60% | 59.87% | 58.60% | 0.101 | 9.91× |
| SubLift | 60.79% | 22.59% | 84.79% | 52.91% | 44.48% | 38.55% | 0.120 | 8.34× |
| WeSubtitle GPU | 14.91% | 75.88% | 85.80% | 25.35% | 5.88% | 2.67% | — | — |

**Why report more than exact text?** Lite found 8,110 exact cues but also produced 1,141 extra cues. The full system found fewer exact cues, yet returned only 177 extra cues. Extra output lowers character precision without necessarily reducing the number of correct reference cues. An extra cue might be a logo, a street sign, a nameplate or an incorrect split. It is not necessarily a watermark error.

| System | Exact | Missed | Extra cues | Extra cue chars | Both | Joint | Layout |
|---|---:|---:|---:|---:|---:|---:|---:|
| SubSpeechFlow-Lite | 8110 | 141 | 1141 | 10623 | 6073 | 5959 | 1005 |
| SubSpeechFlow | 7617 | 271 | 177 | 4111 | 6287 | 5877 | 941 |
| FlowOCR | 6871 | 1271 | 632 | 6505 | 4010 | 3925 | 919 |
| SubLift | 5132 | 1907 | 240 | 5004 | 2979 | 2582 | 0 |
| WeSubtitle GPU | 1259 | 6406 | 251 | 4951 | 394 | 179 | 0 |

| System | Cue P | Cue R | Cue F1 | Char. F1 | Aligned CER ↓ | Transcript CER ↓ |
|---|---:|---:|---:|---:|---:|---:|
| SubSpeechFlow-Lite | 87.92% | 98.33% | 92.83% | 94.69% | 3.24% | 8.89% |
| SubSpeechFlow | 97.88% | 96.79% | 97.33% | 95.32% | 6.28% | 7.10% |
| FlowOCR | 91.90% | 84.94% | 88.29% | 90.64% | 13.07% | 14.32% |
| SubLift | 96.46% | 77.41% | 85.89% | 65.16% | 51.00% | 49.50% |
| WeSubtitle GPU | 89.02% | 24.12% | 37.95% | 39.14% | 75.09% | 74.94% |

| System | Start | End | Both | Joint | Multiline text | Layout |
|---|---:|---:|---:|---:|---:|---:|
| SubSpeechFlow-Lite | 94.52% | 93.86% | 90.67% | 88.97% | 94.54% | 94.54% |
| SubSpeechFlow | 95.28% | 95.28% | 93.86% | 87.74% | 91.63% | 88.52% |
| FlowOCR | 64.45% | 65.48% | 59.87% | 58.60% | 86.45% | 86.45% |
| SubLift | 54.66% | 54.78% | 44.48% | 38.55% | 0.00% | 0.00% |
| WeSubtitle GPU | 5.88% | 29.77% | 5.88% | 2.67% | 0.00% | 0.00% |

For example, the full system placed both boundaries within tolerance on 6,287 cues. Of these, 5,877 also had the correct text. Its joint score is **5,877 / 6,698 = 87.74%**, not 5,877 / 6,287.

## Results by displayed language

Start, end and both use a ±100 ms tolerance. Layout requires the correct line breaks as well as the text. A dash means the metric has no denominator or no comparable runtime. See the [distribution](README.en.md#coverage-and-limits) before comparing groups.

### Simplified Chinese

| System | Exact | Miss ↓ | Char. P | Char. R | Start | End | Both | Joint | Layout |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SubSpeechFlow-Lite | 98.70% | 0.84% | 97.56% | 99.65% | 95.22% | 94.27% | 91.11% | 90.90% | — |
| SubSpeechFlow | 95.63% | 1.05% | 96.21% | 99.15% | 98.65% | 98.80% | 98.31% | 95.10% | — |
| FlowOCR | 90.48% | 7.54% | 92.59% | 92.97% | 89.12% | 87.10% | 84.62% | 83.79% | — |
| SubLift | 90.23% | 4.00% | 99.03% | 96.98% | 81.03% | 82.01% | 69.57% | 65.92% | — |
| WeSubtitle GPU | 0.00% | 100.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | — |

### Traditional Chinese

| System | Exact | Miss ↓ | Char. P | Char. R | Start | End | Both | Joint | Layout |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SubSpeechFlow-Lite | 99.18% | 0.63% | 98.47% | 99.39% | 99.36% | 99.36% | 99.36% | 99.18% | — |
| SubSpeechFlow | 85.77% | 10.06% | 88.66% | 90.28% | 87.27% | 87.36% | 85.16% | 83.42% | — |
| FlowOCR | 33.73% | 65.10% | 91.46% | 35.94% | 24.36% | 33.70% | 24.18% | 23.90% | — |
| SubLift | 36.63% | 41.34% | 28.83% | 40.10% | 52.84% | 52.47% | 47.16% | 33.33% | — |
| WeSubtitle GPU | 90.12% | 7.52% | 91.64% | 92.85% | 12.64% | 92.49% | 12.64% | 12.27% | — |

### English

| System | Exact | Miss ↓ | Char. P | Char. R | Start | End | Both | Joint | Layout |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SubSpeechFlow-Lite | 91.11% | 7.86% | 99.34% | 94.88% | 88.65% | 88.47% | 83.60% | 82.88% | 95.95% |
| SubSpeechFlow | 93.33% | 5.98% | 97.32% | 95.10% | 94.59% | 95.50% | 93.69% | 92.97% | 94.18% |
| FlowOCR | 89.91% | 7.35% | 99.37% | 91.17% | 72.97% | 95.14% | 72.79% | 70.99% | 89.37% |
| SubLift | 8.38% | 90.94% | 77.01% | 5.04% | 8.83% | 9.01% | 8.47% | 8.11% | 0.00% |
| WeSubtitle GPU | 0.00% | 100.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |

### German

| System | Exact | Miss ↓ | Char. P | Char. R | Start | End | Both | Joint | Layout |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SubSpeechFlow-Lite | 89.53% | 2.15% | 81.20% | 97.17% | 94.71% | 93.74% | 91.05% | 85.27% | 93.71% |
| SubSpeechFlow | 82.06% | 2.15% | 89.84% | 98.18% | 94.23% | 93.74% | 90.28% | 78.15% | 85.18% |
| FlowOCR | 81.59% | 8.13% | 92.23% | 89.74% | 10.30% | 0.67% | 0.10% | 0.10% | 84.73% |
| SubLift | 27.94% | 2.80% | 92.44% | 60.37% | 28.68% | 27.05% | 7.70% | 2.12% | 0.00% |
| WeSubtitle GPU | 24.77% | 5.05% | 92.25% | 62.25% | 24.64% | 94.71% | 24.64% | 4.33% | 0.00% |

### Korean

| System | Exact | Miss ↓ | Char. P | Char. R | Start | End | Both | Joint | Layout |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SubSpeechFlow-Lite | 88.43% | 2.89% | 91.49% | 97.20% | 88.52% | 88.25% | 80.77% | 75.30% | — |
| SubSpeechFlow | 72.89% | 6.14% | 94.16% | 94.25% | 94.26% | 93.46% | 92.26% | 71.43% | — |
| FlowOCR | 85.30% | 6.87% | 90.18% | 93.17% | 84.25% | 85.58% | 77.44% | 71.43% | — |
| SubLift | 0.00% | 83.73% | 2.30% | 0.16% | 12.42% | 11.88% | 8.95% | 0.00% | — |
| WeSubtitle GPU | 0.00% | 100.00% | — | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | — |

## Metrics

**Match in time before comparing text.** For the original benchmark, [score.py](score.py) removes 12 specified ignore intervals from both timelines. Positive-duration predictions wholly inside an ignored interval do not count. Only the overlapping portion is removed for a crossing cue. The scorer matches in temporal order, one to one, with temporal intersection over union (IoU) ≥ 0.5. It maximizes the number of matches and then their summed IoU. Text does not decide matches. Boundary errors use the original, uncompressed timestamps.

**Normalize both texts.** Apply Unicode NFKC and case folding, keep letters and digits, and use OpenCC `tw2s` for Chinese. Whitespace, punctuation and mapped script variants do not affect exact text. Homophones are not substituted. All groups use characters, not words. For layout the scorer normalizes each line separately, also treating the full-width vertical bar as a line break.

| Field | Calculation |
|---|---|
| `exact` / `cfound` | Matched cues with identical normalized text divided by all references / matched references, respectively. |
| `loss` | Unmatched references divided by all references. A missed cue cannot pass a text or timing check. |
| `precision` / `recall` | Matched cues divided by valid predictions / all references. Cue F1 is twice the matches divided by the sum of those denominators. |
| `unmatched_per_hour` | Extra predictions divided by input hours. |
| `start100` / `end100` | Eligible cues with the corresponding boundary within 100 ms, divided by all eligible cues. |
| `time100` / `joint100` | Both boundaries pass / both pass and text is exact. Both rates use all timing-eligible references, including misses. |
| `multi_exact` / `line_layout` | For multiline references only: exact joined text / exact lines in order, each divided by all multiline references. See [worked examples](LINE_BREAKS.md). |
| `cp` / `cr` / `cf` | Correctly aligned characters divided by all predicted / reference characters. Character F1 is twice the hits divided by predicted plus reference characters. |
| `aligned_cer` | Sum of per-reference edit distances divided by reference characters. A miss is compared with empty text; unmatched predictions are excluded from this CER. |
| `transcript_cer` | Concatenate predictions and references separately in time order per video. Sum those edit distances and divide by total reference characters. Includes extra output and can exceed 100%. `acc` is one minus this CER, not character precision. |

For character hits, use unit-cost Levenshtein alignment within matched cues, preferring the most correct characters on ties. Missing characters count as deletions and extra output as insertions. Sum counts **before** calculating rates. Do not average video percentages or add `all` rows to language rows. In CSV files, 0.95 denotes 95%; `ok` counts successful outputs and `clean` records resource checks where available.

## Test conditions and timing

Each system had a separate run on an NVIDIA DGX Spark (GB10), reusing models within a batch. The team reran the public scorer against its two complete sets of original predictions. Third-party rows retain the previously measured results under the same scoring rules. These are measurements of the configurations below, not official upstream results.

| System | Configuration and caveats |
|---|---|
| [SubSpeechFlow-Lite](https://github.com/sssggghhh007/SubSpeechFlow-Lite) | Our open-source edition. Visual only; Korean text recognition used the CPU. |
| SubSpeechFlow | Our full system. Visual only. This is the latest complete run on 29 originals. The newer Extreme configuration has no full original run. |
| [FlowOCR](https://github.com/caca2331/FlowOCR) | Version 1.3.0, CUDA, with the corresponding Korean recognizer. |
| [SubLift](https://github.com/Hudea/SubLift/commit/062ba279d410c60ac92a8af9e51eb3128ce7ce33) | CUDA adaptation of commit 062ba279. A CUDA error occurred at shutdown after all 29 outputs were saved. |
| [WeSubtitle](https://github.com/wenet-e2e/wesubtitle) | GPU adaptation, one frame in three. Ten empty-crop failures count as empty predictions; no complete-batch speed. |

| System | Initial load (s) | Later loads (s) | Net (s) | RTF | Speed |
|---|---:|---:|---:|---:|---:|
| SubSpeechFlow-Lite | 1.400 | 0.000 | 2207.716 | 0.100 | 10.03× |
| SubSpeechFlow | 36.266 | 0.743 | 6909.956 | 0.312 | 3.20× |
| FlowOCR | 0.971 | 0.603 | 2234.629 | 0.101 | 9.91× |
| SubLift | 0.648 | 0.000 | 2653.957 | 0.120 | 8.34× |
| WeSubtitle GPU | 0.691 | 1.426 | 4652.181 | — | — |

Net time is the sum of video wall times less measured initial and subsequent model loads. It includes decoding, detection, reading, tracking and export. Later loads include language changes and resumes. Batch time, when available, also includes time between videos. RTF = net seconds / media seconds; speed is its reciprocal. These are single runs. WeSubtitle time includes failed attempts and is diagnostic only.

| Group | WeSubtitle failed IDs | Affected cues |
|---|---|---:|
| Simplified Chinese | `iCJ7nH5wSiQ`、`OPoQuP6yCaQ`、`cW6LPAFJ-bU`、`zWCjsyaBxcU`、`C-tuVUuBv_Q`、`JAY7e5PmFsI`、`NNx8xN9f9hg` | 4264 |
| English | `189743932` | 160 |
| Korean | `171994464`、`171977691` | 830 |

Lite ran at 10.03× across 29 originals. The 16 originals selected for Extreme ran at 12.94×; the pre-encoded derivatives ran at 20.43×. About 93% of the time saved came from four originally 4K titles. [See paired timings and exclusions](extreme/README.en.md#matched-runtime).

## Reuse and limitations

[Quality and counts](quality.csv) · [145 per-video records](per_video.csv) · [Runtime](speed.csv) · [How to score your own output](README.en.md#run-an-evaluation)

Publisher tracks are not frame-by-frame human transcriptions. Uncertain display boundaries can be excluded from timing while retaining the text. These videos informed development. Language, genre, source, resolution and duration vary together. Do not infer performance on moving subtitles, speaker identification or speech recognition. Do not mix these results with earlier synthetic benchmarks, partial runs or the optional tracks.
