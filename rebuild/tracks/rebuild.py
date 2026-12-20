"""Rebuild candidate references from independently obtained publisher files. No network."""
import argparse
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent


def digest(file):
    with file.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def ms(stamp):
    h,m,s,frac=map(int,re.split(r'[:.]',stamp))
    return ((h*60+m)*60+s)*1000+frac


def parse(file):
    track=file.read_text(encoding='utf-8-sig')
    if not track.startswith('WEBVTT'):
        raise ValueError('Not a VTT: '+str(file))
    entries=[]
    for block in re.split(r'\n\s*\n',track.strip()):
        parts=block.splitlines()
        pos=next((i for i,line in enumerate(parts) if '-->' in line),None)
        if pos is None:
            continue
        a,b=parts[pos].split('-->')
        start,end=ms(a.strip()),ms(b.split()[0])
        if end<=start or not parts[pos+1:]:
            raise ValueError('Invalid cue')
        entries.append(dict(cue=len(entries)+1,start_ms=start,end_ms=end,lines=parts[pos+1:]))
    return entries


def rebuild(sources, paths, output):
    inputs, rows = [], []
    if not paths or len(set(x['id'] for x in sources))!=len(sources):
        raise ValueError('Missing/duplicate sources')
    by_id={x['id']:x for x in sources}
    for key in sorted(paths):
        rec=by_id[key]
        video,track=[Path(p).resolve() for p in paths[key]]
        if digest(video)!=rec['video_sha256'] or digest(track)!=rec['vtt_sha256']:
            raise ValueError('Different publisher file or remux: '+key)
        cues=parse(track)
        if len(cues)!=rec['cues'] or sum(len(c['lines'])>1 for c in cues)!=rec['multi']:
            raise ValueError('Unexpected VTT contents: '+key)
        inputs.append(dict(video_id=key,file=str(video)))
        repeated=set()
        for previous,current in zip(cues,cues[1:]):
            if previous['lines']==current['lines'] and current['start_ms']-previous['end_ms']<=250:
                repeated.update([previous['cue'],current['cue']])
        for item in cues:
            num=item['cue']
            item.update(video_id=key,lang=rec['lang'],source_cues=[num],
                        timing_score=num not in repeated and num not in rec['review_edges'],
                        repeated_text=num in repeated,source_status='private_candidate')
            rows.append(item)
    output.mkdir(parents=True,exist_ok=False)
    for name, records in [('inputs',inputs),('publisher_reference',rows)]:
        with (output/(name+'.jsonl')).open('x',encoding='utf8',newline='\n') as f:
            for obj in records:
                print(json.dumps(obj,ensure_ascii=False),file=f)
    print(len(inputs),len(rows),sum(r['timing_score'] for r in rows),sum(r['repeated_text'] for r in rows))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('media_dir',type=Path)
    parser.add_argument('output_dir',type=Path)
    args=parser.parse_args()
    sources=json.loads((HERE/'sources.json').read_text(encoding='utf8'))
    files={x['id']:[args.media_dir/(x['id']+ext) for ext in ('.mp4','.vtt')] for x in sources}
    rebuild(sources,{k:v for k,v in files.items() if any(p.exists() for p in v)},args.output_dir)
