# Audio Hour v1 · Speech boundaries and text alignment

[English home](../README.en.md) · [中文](README.md) · [Clip index](segments.jsonl) · [Time-only labels](boundaries.jsonl)

A subtitle may appear before someone starts speaking or remain after the last word. A visually exact subtitle can therefore produce a bad training clip: the first syllable may be missing, or a second speaker may enter at the end. Audio Hour measures whether your **actual audio cuts** match the intended text. Use it to estimate the cleanup needed before considering automatic speech recognition (ASR) training.

## Reconstruct the clips

Start with the [authorized 2.0 reconstruction](../rebuild/README.en.md). Use Python 3.11+, FFmpeg and ffprobe (checked with 8.1). Reserve 5 GB and use a new output directory. From the kit root run:

~~~bash
python audio/build.py rebuilt audio-hour
~~~

No network, model or API key is required. Five videos are copied whole and six are cut at keyframes without re-encoding. The builder checks source hashes, first keyframes on cuts, audio/video offsets, duration and original cue keys. The 11 clips run from about 3:10 to 6:52 each and total **1:00:06.100**. Nothing is spliced or retimed. Container durations may differ from planned cuts by a few milliseconds because of packet boundaries.

| Displayed text / speech | Clips | Speech intervals | Stronger pairs |
|---|---:|---:|---:|
| Simplified Chinese / Mandarin | 4 | 707 | 161 |
| Traditional Chinese / Cantonese | 1 | 140 | 19 |
| English | 1 | 36 | 4 |
| German | 4 | 386 | 13 |
| Korean | 1 | 60 | 2 |
| Total | 11 | 1,329 | 199 |

## How the labels were made

The team combined GPT-6.3 Astra listening in context with word alignment, voice activity detection, energy changes in original and pre-emphasized audio, reviews of adjacent utterances and manual spot checks. Of 1,330 cues, Astra returned 1,219 usable suggestions, 87 uncertain responses and no response on 24. Disagreements and gaps were reviewed with additional listening and local acoustic evidence. One repeated utterance could not be separated reliably and remains null.

**The project team reports a mean boundary error below 50 ms on a manual spot check of 30 items.** This is a sample mean, not a maximum error, a corpus-wide estimate or a claim that every cue was manually verified. Separate onset and offset error distributions were not reported. Model listening checks are distinct from human review.

Of 1,329 intervals, 199 have stronger evidence at both boundaries. The other 1,130 remain useful for review and coverage analysis. Higher-evidence boundaries generally require agreement across methods, support from word positions and acoustic changes, and no high-risk flags. This subset favors Simplified Chinese and easier boundaries. Do not use it alone to rank languages.

## Read the time fields

- `segments.jsonl`: `source_start_ms` and `source_end_ms` locate each clip in the original video. The audio/video start offset `clip_delta_ms` has already been accounted for. **Do not apply it again.**
- `boundaries.jsonl`: join on `video_id` and `cue`. Display times are `start_ms` and `end_ms`. Speech times are `audio_start_ms` and `audio_end_ms`. All four use milliseconds from the clip's first video frame. `probe_start`, `probe_end` and `probe_pair` mark stronger evidence for onset, offset and both.
- Under `audio-hour/reference/`, `all.jsonl` joins local text to all 1,330 display cues. `audio.jsonl` contains the 1,329 speech intervals. `pairs.jsonl` contains the 199 stronger pairs. These sets overlap. `timing_score` applies only to display timing.

## Evaluate your cuts

Pass only the media listed in `audio-hour/inputs.jsonl` to the extractor. Use one [prediction JSONL](../README.en.md#run-an-evaluation) per clip, including empty files on failure. For each row, set `start` and `end` to the times in **seconds** that would actually be used to cut the audio, and `text` to its associated transcript. Do not supply the reference labels at inference.

~~~bash
python -m pip install opencc-python-reimplemented==0.1.7
python audio/score_audio.py audio-hour pred-audio audio-results.json
~~~

The scorer matches against speech intervals, not display intervals, using monotonic one-to-one temporal IoU ≥ 0.5. It maximizes match count, then summed IoU, before filtering by evidence flags.

| Output | Interpretation |
|---|---|
| `all_candidates` | All 1,329 intervals, including misses |
| `strong_pairs` | The 199 items supported at both ends |
| `strong_start` / `strong_end` | 423 onsets / 342 offsets supported individually |
| `median_ms` / `p90_ms` | Median and nearest-rank 90th percentile of absolute error on matched items only |
| `hit_100ms` / `hit_200ms` | Fraction within tolerance, counting misses as failures. For both ends use the larger absolute error. |
| `exact_and_both_100ms` | Normalized text is exact and both boundaries are within 100 ms, divided by all items in that group |

Report both the full and stronger-pair results. Extra predictions are not directly penalized here. Also inspect unmatched predictions and character precision on the visual benchmark.

Alignment does not certify a verbatim transcript or convey training rights. Check for paraphrases, dialect differences, overlap, dubbing, omissions, poor audio and licensing restrictions. Keep these clips and their source videos out of training if you intend to evaluate on them.
