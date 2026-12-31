# SubSpeechBench · Release notes

[English home](README.en.md) · [中文](CHANGELOG.md)

## 2027-01-01 · English documentation

Added a complete English guide, original and stress-test results by language, source preparation, scoring examples, audio label interpretation and source credits. Updated the download kit and both dataset cards. Media selection, labels, scores and executable code are unchanged.

## 2027-01-01 · Extreme v2 and Audio Hour v1

- **Original 2.0:** Retained the 29 inputs, 8,442 references and scoring rules. Replaced the earlier in-house rows with one full run each for SubSpeechFlow-Lite and SubSpeechFlow. Third-party baselines were retained, not rerun. Updated the [report](REPORT.en.md), [quality](quality.csv), [runtime](speed.csv) and [145 per-video records](per_video.csv). Removed obsolete ASR-only columns.
- **[Extreme v2](extreme/README.en.md):** Added 16 full videos reconstructed locally (3:00:03.165), with compression, moving watermarks and multilingual distractors. Includes paired scoring, language breakdowns and [32 per-video results](extreme/per_video.csv). The full system used a different configuration here than on the original leaderboard.
- **[Runtime clarification](extreme/README.en.md#matched-runtime):** Lite ran at 12.94× on the 16 original titles and 20.43× on pre-encoded derivatives. Most of the time saved came from four originally 4K videos. Media preparation and model loads are excluded.
- **[Audio Hour v1](audio/README.en.md):** Added 11 clips reconstructed with the original sound, 1,329 speech intervals, one unresolved cue and 199 stronger pairs. Includes time-only labels, local text joining, clip creation and scoring. The team reports a mean boundary error below 50 ms on 30 manually sampled items, not a guarantee for the entire set.

Existing users can reuse their 2.0 originals and rebuilt directory. Build each extension in a separate directory. Third-party video and subtitle text are not distributed.

## Earlier releases

- [Hard v1](hard/README.en.md) introduced four controlled visual impairment profiles on 14 matched titles.
- Original 2.0 replaced synthetic tests with full-length videos released with burned-in subtitles and original audio.
