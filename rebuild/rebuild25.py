"""Offline reconstruction: verified publisher tracks only; run with Python 3.11+."""
from pathlib import Path
import argparse, sys, json, subprocess, tempfile
from collections import Counter
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here/'tracks'))
from rebuild import rebuild, digest

def read(p):return json.loads(p.read_text(encoding='utf8'))
def rows(p):return [json.loads(s) for s in p.read_text(encoding='utf8').splitlines() if s]
def write(p,records):
    with p.open('x',encoding='utf8',newline=chr(10)) as f:
        for r in records:print(json.dumps(r,ensure_ascii=False),file=f)

def build(old,paths,out):
    items=read(here/'tracks'/'sources.json')
    if len(items)!=14 or set(paths)!={r['id'] for r in items}:raise ValueError('Require all 14 MP4/VTT pairs')
    if out.exists():raise FileExistsError(out)
    out.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        tmp=Path(tmp)
        first=tmp/'first'
        cmd=[sys.executable,'-B',str(here/'legacy'/'rebuild16.py'),'--out',str(first)]
        for key,val in old.items():cmd.extend(['--'+key,str(val)])
        subprocess.run(cmd,check=True)
        extra=tmp/'extra'
        rebuild(items,paths,extra)
        inputs=rows(first/'inputs.jsonl')+rows(extra/'inputs.jsonl')
        labels=rows(first/'reference/all.jsonl')+rows(extra/'publisher_reference.jsonl')
        ignored=rows(first/'reference/ignore.jsonl')
        durations=read(here/'durations.json')
        if len(inputs)!=29 or {v['video_id'] for v in inputs}!=set(durations):raise ValueError('Unexpected sources')
        stage=tmp/'output'
        ref=stage/'reference'
        ref.mkdir(parents=True)
        stats={}
        for item in inputs:
            key=item['video_id']
            part=[r for r in labels if r['video_id']==key]
            if not part or len({r['cue'] for r in part})!=len(part):raise ValueError(key)
            if not all(0<=r['start_ms']<r['end_ms']<=durations[key] and any(t.strip() for t in r['lines']) for r in part):raise ValueError('Range: '+key)
            if any(a['end_ms']>b['start_ms'] for a,b in zip(part,part[1:])):raise ValueError('Overlap: '+key)
            write(ref/(key+'.jsonl'),part)
            stat=stats.setdefault(part[0]['lang'],Counter())
            stat.update(videos=1,duration_ms=durations[key],cues=len(part),timed=sum(r['timing_score'] for r in part),multiline=sum(len(r['lines'])>1 for r in part),coverage_ms=sum(r['end_ms']-r['start_ms'] for r in part))
        stats['all']=sum(stats.values(),Counter())
        write(stage/'inputs.jsonl',inputs)
        write(ref/'all.jsonl',labels)
        write(ref/'ignore.jsonl',ignored)
        (stage/'summary.json').write_text(json.dumps(stats,indent=2),encoding='utf8')
        stage.rename(out)
        return stats

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('source',type=Path,help='Directory with base_files, media, tracks and paired')
    ap.add_argument('output',type=Path)
    args=ap.parse_args()
    folder=args.source/'paired'
    old={k:args.source/('base_files' if k.startswith('base') else k) for k in ('base-media','base-tracks','media','tracks')}
    files={r['id']:[folder/(r['id']+ext) for ext in ('.mp4','.vtt')] for r in read(here/'tracks/sources.json')}
    print(build(old,files,args.output))
