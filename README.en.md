# SubSpeechBench · Burned-in subtitle extraction and speech alignment

[中文](README.md) · [Results by language](REPORT.en.md) · [Source preparation](rebuild/README.en.md) · [Metrics](REPORT.en.md#metrics) · [Release notes](CHANGELOG.en.md)

SubSpeechBench tests whether a system can read subtitles already visible in a video, keep their line breaks and recover when they appear and disappear. **Audio Hour** asks a different question: if you cut the audio using the timestamps your system produced, do you get the words you intended to keep?

The original set contains **29 full videos, 6 h 9 min and 8,442 subtitle cues**. The videos cover cooking, car reviews, interviews, travel, lectures and German lessons. They retain their original sound, graphics and predominantly fixed-position subtitles. References come from separate tracks supplied by publishers or source collections. No dialogue was rendered onto the originals for this benchmark.

**Download the complete kit:** [Hugging Face](https://huggingface.co/datasets/sssggghhh/SubSpeechBench/resolve/main/SubSpeechBench-2.0-Extreme-v2-Audio-Hour-v1.zip) · [ModelScope](https://modelscope.cn/datasets/sssggghhh/SubSpeechBench/resolve/master/SubSpeechBench-2.0-Extreme-v2-Audio-Hour-v1.zip) · [GitHub repository](https://github.com/sssggghhh007/SubSpeechBench)

The kit includes source indices, timing labels, builders, scorers and results. It does not include third-party footage, soundtrack files, subtitle text, model weights or per-cue predictions. You can analyze the published results without downloading media.

## Choose a track

| Track | Inputs | Duration | What it measures |
|---|---:|---:|---|
| [Original 2.0](rebuild/README.en.md) | 29 videos | 6:08:59.692 | Text, display timing and line breaks on 8,442 cues |
| [Hard v1](hard/README.en.md) | 14 videos | 2:49:44.222 | Four alternating degradation profiles, 3,447 cues |
| [Extreme v2](extreme/README.en.md) | 16 videos | 3:00:03.165 | Heavy compression, moving watermarks and distracting text, 3,693 cues |
| [Audio Hour v1](audio/README.en.md) | 11 clips | 1:00:06.100 | Speech onset and offset for 1,329 cues |

All three extensions reuse original footage. Do not add their durations, treat them as independent samples or use one split for training and another for testing.

## Run an evaluation

1. Follow the [source guide](rebuild/README.en.md) to obtain authorized originals and publisher tracks. Use Python 3.11+ and run commands from the repository or extracted kit root. Install FFmpeg and ffprobe for media processing.
2. Prepare the original set once. If you already have `rebuilt/` and its original files, skip the first command.

~~~bash
python rebuild/rebuild25.py materials rebuilt
python -m pip install opencc-python-reimplemented==0.1.7
~~~

3. Run your extractor on **only the video paths** in `rebuilt/inputs.jsonl`. Disable sidecar subtitle loading. Keep reference files separate. Write one UTF-8 file per video to `pred-clean/VIDEO_ID.jsonl`. Use the exact ID from the [manifest](manifest.jsonl), not the video filename. Each line is one JSON object. Timestamps are **seconds from the first video frame**, whereas source references use milliseconds. Preserve line breaks with `\n`.

~~~json
{"start": 1.25, "end": 3.8, "text": "The train leaves\nat seven."}
~~~

4. Supply all 29 files, including an empty file for each failed video. Record failures separately. The output report path must not already exist.

~~~bash
python score.py rebuilt pred-clean original-results.json
~~~

The JSON report contains `all`, `by_language` and `videos`. Read [how the scores work](REPORT.en.md#metrics) before comparing results. Each optional track starts directly from `rebuilt`; run only the commands you need. See the linked guides above for dependencies and scoring.

~~~bash
python hard/build.py rebuilt hard-v1
python extreme/build.py rebuilt extreme-v2
python audio/build.py rebuilt audio-hour
~~~

## Original leaderboard

| System | Exact ↑ | Miss ↓ | Char. P ↑ | Char. R ↑ | Both ±100 ms ↑ | Joint ↑ | RTF ↓ | Speed ↑ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| SubSpeechFlow-Lite | 96.07% | 1.67% | 92.00% | 97.55% | 90.67% | 88.97% | 0.100 | 10.03× |
| SubSpeechFlow | 90.23% | 3.21% | 93.77% | 96.92% | 93.86% | 87.74% | 0.312 | 3.20× |
| FlowOCR | 81.39% | 15.06% | 93.90% | 87.60% | 59.87% | 58.60% | 0.101 | 9.91× |
| SubLift | 60.79% | 22.59% | 84.79% | 52.91% | 44.48% | 38.55% | 0.120 | 8.34× |
| WeSubtitle GPU | 14.91% | 75.88% | 85.80% | 25.35% | 5.88% | 2.67% | — | — |

Exact and miss rates use all 8,442 cues. Both requires the predicted start and end to be within 100 ms of the displayed subtitle boundaries. Joint also requires exact normalized text. Both and joint use the 6,698 timing-eligible cues. Character precision (P) includes extra output; character recall (R) includes missed text. Lower real-time factor (RTF) is faster.

Lite recovered the most exact cues. The full system returned fewer unmatched predictions (177 vs. 1,141) and placed both display boundaries correctly more often. WeSubtitle GPU produced output for 19 of 29 videos. The other ten count as empty predictions, so we report no full-batch speed. [Full report and configurations](REPORT.en.md) · [Per-video results](per_video.csv) · [Runtime](speed.csv)

## Extreme leaderboard

| System | Exact ↑ | Miss ↓ | Char. P ↑ | Char. R ↑ | Both ±100 ms ↑ | Joint ↑ | RTF ↓ | Speed ↑ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| SubSpeechFlow | 72.43% | 19.25% | 74.84% | 82.61% | 62.74% | 58.68% | 0.115 | 8.70× |
| SubSpeechFlow-Lite | 69.65% | 21.72% | 26.33% | 72.88% | 57.06% | 53.44% | 0.049 | 20.43× |

**Why is Lite faster on Extreme?** On the same 16 titles, Lite ran at **12.94×** on the original files and **20.43×** on the pre-encoded 288–360p H.264 videos. Lower input wait and detection costs outweighed extra OCR work. The four originally 4K videos accounted for about 93% of the time saved. Neither rate includes video preparation or model loading. The 29-video result of 10.03× covers a different mix of videos. [Matched runtime breakdown](extreme/README.en.md#matched-runtime)

The full system returned 2,711 fewer extra cues than Lite on Extreme. Both ran without ASR. The full system used a newer configuration here than on the original leaderboard; that configuration has no complete 29-video run. Do not interpret a difference across these two tables as the effect of degradation alone. These are development regression results, not a blind evaluation.

## Speech alignment

[Audio Hour](audio/README.en.md) pairs display times with estimated speech times. The team combined GPT-6.3 Astra listening, word alignment, voice activity detection, acoustic checks and manual spot checks. The team reports mean boundary error below 50 ms on 30 manually sampled items. This is not a corpus-wide guarantee. Of 1,329 intervals, 199 have stronger evidence at both ends. Use this track to assess audio cuts before considering ASR training, not as proof of verbatim transcription, training eligibility or permission.

## Coverage and limits

| Displayed text | Videos | Duration | Cues | Timed | Multiline |
|---|---:|---:|---:|---:|---:|
| Simplified Chinese | 8 | 2:47:02.249 | 4,854 | 3,263 | 0 |
| Traditional Chinese | 4 | 0:37:53.759 | 1,103 | 1,092 | 0 |
| English | 2 | 0:49:33.768 | 585 | 555 | 395 |
| Korean | 2 | 0:54:29.916 | 830 | 749 | 0 |
| German | 13 | 1:00:00.000 | 1,070 | 1,039 | 668 |
| Total | 29 | 6:08:59.692 | 8,442 | 6,698 | 1,063 |

Groups refer to **displayed text**, not spoken language. The Traditional Chinese videos have Cantonese audio. One English track translates Mandarin speech. English and Korean have just two titles each, and the German titles come from one series. The benchmark does not test arbitrary moving subtitle regions or speaker identification. Version 2.0 replaced the [earlier synthetic benchmark](https://github.com/sssggghhh007/SubSpeechBench/tree/87345b25a2ca49907d36bdf0fcbcb37ce5adc55d); its results are not directly comparable.

[Apache-2.0](LICENSE) covers our code, timing indices and original evaluation materials only. Third-party media and subtitle tracks retain their own terms. See [credits and usage rights](NOTICE.en.md) and [file checksums](SHA256SUMS).
