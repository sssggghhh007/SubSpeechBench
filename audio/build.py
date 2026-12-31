"""Rebuild Audio Hour v1 clips and join time-only labels to local reference text."""
import argparse
import hashlib
import json
import shutil
import subprocess as sp
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def rows(path):
    return [json.loads(x) for x in path.read_bytes().splitlines() if x.strip()]


def write(path, items):
    with path.open('x', encoding='utf8', newline='\n') as out:
        for x in items:
            print(json.dumps(x, ensure_ascii=False), file=out)


def keyframe(path, ms):
    data = sp.check_output(['ffprobe','-v','error','-read_intervals',
        f'{max(0,ms-300)/1000}%{(ms+6000)/1000}', '-select_streams','v:0',
        '-show_packets','-show_data_hash','SHA256','-show_entries',
        'packet=pts_time,data_hash,flags','-of','json',str(path)])
    for p in json.loads(data)['packets']:
        if 'K' in p['flags'] and abs(float(p['pts_time'])*1000-ms)<1:
            return p['data_hash']
    raise ValueError(f'No expected keyframe: {path.name} at {ms} ms')


def cut(src, dest, seg):
    a, b = seg['source_start_ms'], seg['source_end_ms']
    if seg['whole']:
        shutil.copyfile(src, dest)
    else:
        seek = ['-ss',str((a-200)/1000)] if a else []
        sp.run(['ffmpeg','-v','error','-nostdin','-n','-copyts',*seek,'-i',str(src),
                '-ss',str(a/1000),'-to',str(b/1000),'-map','0:v:0','-map','0:a:0',
                '-c','copy','-map_chapters','-1','-avoid_negative_ts','disabled',str(dest)],check=True)
        if keyframe(src,a)!=keyframe(dest,0):
            raise ValueError('Wrong first frame: '+dest.name)
    probe = json.loads(sp.check_output(['ffprobe','-v','error','-show_entries',
        'stream=codec_type,start_time:format=duration','-of','json',str(dest)]))
    pts = {s['codec_type']:float(s['start_time']) for s in probe['streams']}
    delta = round((pts['audio']-pts['video'])*1000)
    duration = round(float(probe['format']['duration'])*1000)
    if abs(duration-seg['duration_ms'])>40 or abs(delta-seg['clip_delta_ms'])>1:
        raise ValueError(f'Timeline mismatch: {dest.name} duration={duration}, delta={delta}; use FFmpeg 8.1')
    return dict(video_id=seg['video_id'],duration_ms=duration,clip_delta_ms=delta)


def build(base, dst):
    if dst.exists():
        raise FileExistsError(dst)
    sources = {r['video_id']:Path(r['file']) for r in rows(base/'inputs.jsonl')}
    manifest = {r['video_id']:r for r in rows(HERE.parent/'manifest.jsonl')}
    refs = {(r['video_id'],r['cue']):r for r in rows(base/'reference/all.jsonl')}
    segments = {r['video_id']:r for r in rows(HERE/'segments.jsonl')}
    labels = rows(HERE/'boundaries.jsonl')
    if set(sources)!=set(manifest) or len(refs)!=8442 or len(segments)!=11:
        raise ValueError('Expected a complete SubSpeechBench 2.0 reconstruction')
    if len(labels)!=1330 or len({(r['video_id'],r['cue']) for r in labels})!=1330:
        raise ValueError('Invalid audio index')
    for r in labels:
        k = r['video_id']
        seg = segments[k]
        ref = refs[k,r['cue']]
        if any(r[t]+seg['source_start_ms']!=ref[t] for t in ('start_ms','end_ms')):
            raise ValueError(f'Reference mismatch: {k}, cue {r["cue"]}')
        r.update(lang=seg['lang'],spoken=seg['spoken'],lines=ref['lines'],timing_score=ref['timing_score'])
    dst.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dst.parent) as tmp:
        stage = Path(tmp)/'stage'
        (stage/'input').mkdir(parents=True)
        refdir = stage/'reference'
        refdir.mkdir()
        inputs, checks = [], []
        for k, seg in segments.items():
            print('Audio Hour:',k,flush=True)
            src = sources[k]
            with src.open('rb') as f:
                if hashlib.file_digest(f,'sha256').hexdigest()!=manifest[k]['video_sha256']:
                    raise ValueError('Wrong original: '+k)
            dest = stage/'input'/(k+src.suffix)
            checks.append(cut(src,dest,seg))
            inputs.append(dict(video_id=k,file=str(dst/'input'/dest.name)))
        write(stage/'inputs.jsonl',inputs)
        write(stage/'media_checks.jsonl',checks)
        write(refdir/'all.jsonl',labels)
        write(refdir/'audio.jsonl',[r for r in labels if r['audio_start_ms'] is not None])
        write(refdir/'pairs.jsonl',[r for r in labels if r['probe_pair']])
        stage.rename(dst)


if __name__=='__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('rebuilt',type=Path)
    ap.add_argument('output',type=Path)
    args = ap.parse_args()
    build(args.rebuilt,args.output.resolve())
