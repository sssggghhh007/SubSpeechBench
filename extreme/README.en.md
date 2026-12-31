# Extreme v2 · Compression, watermarks and competing text

[English home](../README.en.md) · [中文](README.md) · [Selected IDs](selection.json) · [Scoring rules](../REPORT.en.md#metrics)

Extreme renders 16 original videos directly, not from Hard v1. Thirteen titles overlap with Hard. The 3:00:03.165 of footage contains 3,693 reference cues, 3,400 eligible for display timing and 698 multiline cues. Original dialogue and audio remain in place.

| Displayed text | Videos | Seconds | Cues |
|---|---:|---:|---:|
| Simplified Chinese | 3 | 2402.870 | 1164 |
| Traditional Chinese | 4 | 2273.759 | 1103 |
| English | 2 | 2973.768 | 585 |
| German | 6 | 1792.560 | 504 |
| Korean | 1 | 1360.208 | 337 |

## Build

[Rebuild 2.0](../rebuild/README.en.md) first. Use Python 3.11+, FFmpeg and ffprobe with libx264, drawtext, gblur and noise. The measured set used FFmpeg 9.0.2. The build procedure was also spot-checked on Windows with FFmpeg 8.1. Reserve at least 2 GB. Run from the kit root:

~~~bash
python extreme/build.py rebuilt extreme-v2
~~~

The builder looks for [Noto Sans CJK Bold](https://github.com/notofonts/noto-cjk/tree/Sans2.004/Sans) and downloads the pinned font if needed. For offline use, add `--font /path/to/NotoSansCJK-Bold.ttc`. It checks the font SHA-256 and does not upload your media. Rerun the same command after interruption to reuse verified records. Never run two writers against the same output. Check for `COMPLETE.json` before scoring.

The builder resizes videos to 288p, 324p or 360p, reduces contrast and saturation, adds blur and time-varying noise, and encodes H.264 at CRF 33–35. **Added channel logos, moving watermarks, teasers, crawls, multilingual text and numbers near dialogue are negative examples.** They should not appear in the extracted subtitles.

The recipe fixes title order, seeds, filters and font. Source hashes, audio payloads, packet counts and presentation timestamps are checked, with at most 1 ms of timestamp drift. FFmpeg, libx264 and font rendering differences can change bytes. Keep the FFmpeg version and local `checks/` records with your results.

## Score

Give the extractor only the media listed in `extreme-v2/inputs.jsonl`. Prepare exactly 16 [prediction files](../README.en.md#run-an-evaluation) in `pred-extreme/`. Use fresh report paths. The scorer reuses the original matching rules and ignore intervals.

~~~bash
python -m pip install opencc-python-reimplemented==0.1.7
python extreme/score_extreme.py extreme-v2 pred-extreme extreme-results.json --clean-predictions pred-clean
~~~

Omit `--clean-predictions pred-clean` to score Extreme alone. For paired comparisons, supply predictions on the 16 original counterparts or all 29 originals, with the **same extraction settings**. Keep the two prediction folders separate. `comparison.extreme_minus_clean` reports differences only for the 16 shared titles. Multiply rates by 100 for percentage points.

## Results on all 16 titles

| System | Exact ↑ | Miss ↓ | Char. P ↑ | Char. R ↑ | Both ±100 ms ↑ | Joint ↑ | RTF ↓ | Speed ↑ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| SubSpeechFlow | 72.43% | 19.25% | 74.84% | 82.61% | 62.74% | 58.68% | 0.115 | 8.70× |
| SubSpeechFlow-Lite | 69.65% | 21.72% | 26.33% | 72.88% | 57.06% | 53.44% | 0.049 | 20.43× |

| System | Exact | Missed | Extra cues | Extra cue chars | Both | Joint | Layout |
|---|---:|---:|---:|---:|---:|---:|---:|
| SubSpeechFlow | 2675 | 711 | 1360 | 19744 | 2133 | 1995 | 523 |
| SubSpeechFlow-Lite | 2572 | 802 | 4071 | 157069 | 1940 | 1817 | 431 |

| System | Initial load (s) | Later loads (s) | Net (s) | RTF | Speed |
|---|---:|---:|---:|---:|---:|
| SubSpeechFlow | 34.972 | 0.000 | 1241.413 | 0.115 | 8.70× |
| SubSpeechFlow-Lite | 1.079 | 1.083 | 528.857 | 0.049 | 20.43× |

Each system ran separately on NVIDIA DGX Spark with models reused within the batch, audio retained and ASR disabled. The full system used a newer configuration than on the original leaderboard. Neither its full 29-video result with this configuration nor third-party Extreme results are available. These videos informed development, so this is a regression test rather than a blind comparison.

The full system returned 1,360 extra cues versus 4,071 for Lite. Exact-cue accuracy uses reference cues as its denominator, while character precision also penalizes spurious text. This explains the much wider gap in character precision. The single Korean title favored Lite on exact text.

## Matched runtime

**Why was Lite faster on harder videos?** The input had already been resized and converted to H.264. The same version of Lite sampled 86,417 frames on the originals and 86,418 on the derivatives. These measurements exclude video preparation, model loading and offline scoring.

| Original resolution | Videos | Original time | Extreme time | Original speed | Extreme speed |
|---|---:|---:|---:|---:|---:|
| 4K | 4 | 412.03 s | 127.38 s | 6.82× | 22.07× |
| 1080p | 6 | 333.71 s | 330.65 s | 18.58× | 18.75× |
| 360p | 6 | 89.30 s | 70.83 s | 20.07× | 25.31× |
| **Total** | **16** | **835.04 s** | **528.86 s** | **12.94×** | **20.43×** |

The four originally 4K videos account for 284.65 of the 306.18 seconds saved, about **93%**. The 1080p group was nearly unchanged. The 10.03× figure on the main leaderboard includes 13 additional titles.

Input wait fell from 254.82 to 50.31 seconds and detection from 352.14 to 198.90 seconds. Meanwhile, candidate text lines increased from 38,384 to 62,912, pushing accumulated recognition time from 280.53 to 417.86 seconds. Stages overlap, so the figures cannot be added to obtain wall time. Resolution, codec and interference changed together. This is not an algorithm speedup or an isolated codec experiment.

## Results by displayed language

[Aggregate CSV](quality.csv) · [32 per-video rows](per_video.csv). Start, end and both use a 100 ms tolerance. Joint also requires exact text. Layout covers multiline references only.

### Simplified Chinese

| System | Exact | Miss ↓ | Char. P | Char. R | Start | End | Both | Joint | Layout |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SubSpeechFlow | 84.88% | 13.40% | 81.00% | 90.06% | 81.74% | 84.37% | 77.12% | 76.50% | — |
| SubSpeechFlow-Lite | 84.45% | 13.49% | 61.24% | 89.58% | 81.11% | 83.84% | 76.18% | 75.45% | — |

### Traditional Chinese

| System | Exact | Miss ↓ | Char. P | Char. R | Start | End | Both | Joint | Layout |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SubSpeechFlow | 63.19% | 27.65% | 57.21% | 70.69% | 60.07% | 62.55% | 51.65% | 48.17% | — |
| SubSpeechFlow-Lite | 62.65% | 25.48% | 33.67% | 70.57% | 61.08% | 63.74% | 51.92% | 47.89% | — |

### English

| System | Exact | Miss ↓ | Char. P | Char. R | Start | End | Both | Joint | Layout |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SubSpeechFlow | 85.98% | 9.40% | 84.17% | 89.85% | 82.34% | 81.98% | 72.79% | 69.55% | 88.10% |
| SubSpeechFlow-Lite | 72.99% | 22.39% | 20.47% | 73.90% | 62.34% | 62.16% | 48.29% | 45.23% | 70.13% |

### German

| System | Exact | Miss ↓ | Char. P | Char. R | Start | End | Both | Joint | Layout |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SubSpeechFlow | 64.68% | 15.28% | 69.95% | 74.92% | 70.04% | 70.87% | 59.71% | 51.45% | 57.76% |
| SubSpeechFlow-Lite | 59.92% | 23.61% | 25.80% | 64.34% | 59.71% | 62.81% | 49.17% | 43.18% | 50.83% |

### Korean

| System | Exact | Miss ↓ | Char. P | Char. R | Start | End | Both | Joint | Layout |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SubSpeechFlow | 47.77% | 35.01% | 53.53% | 66.81% | 55.06% | 55.38% | 44.62% | 33.23% | — |
| SubSpeechFlow-Lite | 50.15% | 33.83% | 33.91% | 67.27% | 55.38% | 55.70% | 44.62% | 36.39% | — |
