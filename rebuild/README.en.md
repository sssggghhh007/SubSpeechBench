# Rebuild the original 29-video benchmark

[English home](../README.en.md) · [中文](README.md) · [Source credits and rights](../NOTICE.en.md) · [Scoring](../REPORT.en.md#metrics)

Use Python 3.11 or later. Run all commands from the repository or extracted kit root. Reserve at least **31 GB** for the originals, plus space for remuxing, caches and optional tracks. The reconstruction script works offline once the files are in place. It verifies the specified source versions and references the local videos without moving them.

## Prepare the originals

Obtain only materials you are permitted to use. The [index](../manifest.jsonl) lists each video ID, source page, language, dimensions, duration and expected hash. Its `source` paths are relative to `rebuild/`. File names below are case-sensitive.

~~~text
materials/
  base_files/    7 WebM videos and their 7 VTT files
  media/         8 Simplified Chinese WebM originals
  tracks/        8 publisher VTT files for those originals
  paired/        14 MP4 videos and 14 VTT files, each named by ID
~~~

### Seven Wikimedia Commons pairs

Use `media` and `captions` in the [Commons manifest](legacy/kit/manifest.json). Keep each listed `filename`, e.g. `151770398.webm` and `151770398.zh-Hant.vtt`. Alternatively, the following optional command fetches **only these seven pairs** and creates a separate preview directory:

~~~bash
python rebuild/legacy/kit/prepare.py --source materials/base_files --out commons-check --download
~~~

### Eight Simplified Chinese pairs

Use the [source list](legacy/local_sources/sources.json). Save `original_media_url` as `materials/media/<original_media_filename>` and `publisher_reference_url` as `materials/tracks/<publisher_reference_filename>`. Do not substitute an MP4 preview, automatic captions or a re-encoded copy.

### Thirteen German lessons and one English lecture

Use `page`, `video` and `track` in the [paired index](tracks/sources.json). Save each pair as `materials/paired/<id>.mp4` and `materials/paired/<id>.vtt`, for example `dw_79200131.mp4` and `dw_79200131.vtt`.

- **English:** use the burned-in version `ipnsigacademy2_captioned.mp4` and save it locally as `ipnsigacademy2.mp4`. Pair it with `ipnsigacademy2.vtt`.
- **German:** select the unencrypted 640×360 UT rendition with visible subtitles. Use the specified official German VTT for the same lesson and duration. Feed the MPEG-TS segments in playback order as a binary stream to FFmpeg. The reference remux used FFmpeg 8.1. Replace `ID` below with the listed ID. If using a continuous local TS file, replace `pipe:0` with its path. Avoid text pipelines for binary input on Windows.

~~~bash
ffmpeg -n -f mpegts -i pipe:0 -map 0:v:0 -map 0:a:0 -c copy -bsf:a aac_adtstoasc materials/paired/ID.mp4
~~~

## Verify and rebuild

~~~bash
python rebuild/rebuild25.py materials rebuilt
~~~

Use a new output directory. If verification fails, check the filename, release, resolution, subtitle revision and remux settings. Do not bypass a hash mismatch. If a source disappears or access is restricted, contact the publisher.

| Output under `rebuilt/` | Purpose |
|---|---|
| `inputs.jsonl` | Local video paths. Do not move the originals after reconstruction. |
| `reference/all.jsonl` | 8,442 reference cues; `lines` preserves line breaks. Per-video files contain the same cues, not additional data. |
| `reference/ignore.jsonl` | 12 intervals excluded from visual matching. |
| `summary.json` | Counts and durations by group. Subtitle display coverage is not speech duration. |

Timestamps are milliseconds from the first displayed frame. **Do not subtract the DW 120 ms offset again.** Reference preparation preserves source cue IDs, merges specified repeated displays and excludes known mismatches. The IDs need not be consecutive. `timing_score` controls display timing only; `source_status` is not a scoring flag. Some same-text transitions in the English lecture are not timing-eligible.

Keep references and sidecar tracks away from the extractor. [Produce predictions and score the originals](../README.en.md#run-an-evaluation), or build [Hard](../hard/README.en.md), [Extreme](../extreme/README.en.md) or [Audio Hour](../audio/README.en.md) directly from this directory. The optional tracks do not depend on one another.
