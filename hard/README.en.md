# Hard v1 · Paired visual robustness test

[English home](../README.en.md) · [中文](README.md) · [Selected IDs](selection.json) · [Metrics](../REPORT.en.md#metrics)

Hard v1 uses 14 complete videos from the originals. Each title has one degraded counterpart, with the original dialogue already visible and the soundtrack preserved. The 2:49:44.222 of video is reused footage. Original 2.0 leaderboard scores are **not** Hard scores.

| Displayed text | Videos | Duration | Cues | Timed | Multiline |
|---|---:|---:|---:|---:|---:|
| Simplified Chinese | 3 | 40:02.870 | 1,164 | 953 | 0 |
| Traditional Chinese | 2 | 28:58.296 | 863 | 855 | 0 |
| English | 2 | 49:33.768 | 585 | 555 | 395 |
| German | 6 | 28:29.080 | 498 | 482 | 307 |
| Korean | 1 | 22:40.208 | 337 | 316 | 0 |
| **Total** | **14** | **2:49:44.222** | **3,447** | **3,161** | **702** |

## Build

First [reconstruct the originals](../rebuild/README.en.md). Run from the kit root with Python 3.11+, FFmpeg and ffprobe on PATH (tested with 8.1 and libx264). Reserve another 10 GB. No GPU, installed fonts, models or network services are needed for this step.

~~~bash
python hard/build.py rebuilt hard-v1
~~~

After interruption, rerun with `--resume` in the same environment and directory. Verified files are reused, incomplete videos are rebuilt. Do not run multiple writers. Check `COMPLETE.json` before scoring. The builder saves H.264 videos with the original audio in `video/`, the recipe and versions in `job.json` and per-file hashes and packet checks in `verified/`. It verifies audio payloads, stream packet counts and presentation timestamps to within 1 ms. The references keep the original line breaks, timing flags and two ignore intervals.

## What changes

Each 180-second cycle uses four 45-second stages, timed from source presentation timestamps. Short final cycles end with the video. All stages blend the preceding frame at 1/6 with the current frame at 5/6. The builder preserves aspect ratio and frame rate, caps height at 900p without upscaling 360p, and encodes with x264 veryfast at CRF 28.

| Time in cycle | Profile | Changes |
|---|---|---|
| 0–45 s | Re-recording | Blur, chroma shift, luma quantization, translucent logo |
| 45–90 s | Analog TV | Scan lines, varying luma and chroma noise, blinking LIVE graphic |
| 90–135 s | Low contrast | Brighter image, reduced contrast and saturation, blocks, quantization, NEWS bar |
| 135–180 s | Combined | Blur, dimming, color shift, blocks, quantization, scan lines, noise and logo |

[Added graphics](overlays.py) stay in the upper 20% of the image. They are distractors, never reference dialogue. The [filters](degrade.py) seed noise from the first seven hexadecimal digits of the source SHA-256. Encoder and CPU differences can change output bytes. Record versions and hashes. Different stages cover different content, so score differences do not isolate individual filters.

## Compare paired outputs

Give the extractor only the 14 videos in `hard-v1/inputs.jsonl`. Use the same configuration for the originals. Keep caches and prediction folders separate because both sets reuse the same IDs. Use the [prediction format](../README.en.md#run-an-evaluation), with one JSONL file per selected video, including empty files for failures.

~~~bash
python -m pip install opencc-python-reimplemented==0.1.7
python hard/score_hard.py hard-v1 pred-hard hard-report.json --clean-predictions pred-clean
~~~

The clean directory can contain the same 14 IDs or all 29 originals. Only matched titles count. Omit `--clean-predictions pred-clean` for Hard-only scores. Use a new report filename. Results include overall, language and per-title metrics. Multiply `comparison.hard_minus_clean` rate differences by 100 for percentage points. Lower miss rates and CER are better. Report ASR-assisted runs separately. Exclude reconstruction, encoding and offline scoring from inference time.

This controlled stress test does not establish performance on archival footage or moving captions. [Usage rights](../NOTICE.en.md) apply to the original and derived media.
