"""Score predicted speech cuts against Audio Hour v1. Predictions: see README."""
import argparse
import json
import math
import statistics
import sys
from pathlib import Path
from collections import defaultdict

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from score import read, align, normalize


def stats(values):
    valid = sorted(v for v in values if v is not None)
    return dict(n=len(values), matched=len(valid),
                median_ms=statistics.median(valid) if valid else None,
                p90_ms=valid[math.ceil(.9*len(valid))-1] if valid else None,
                **{f'hit_{t}ms':sum(v<=t for v in valid)/len(values) if values else None
                   for t in (100,200)})


def summarize(pairs):
    def err(r, p, edge):
        return abs(r['audio_'+edge+'_ms']-p[edge]) if p is not None else None
    result = dict(n=len(pairs),missing=sum(p is None for r,p,ok in pairs))
    for edge in ('start','end'):
        result[edge] = stats([err(r,p,edge) for r,p,ok in pairs])
    worst = [max(err(r,p,'start'),err(r,p,'end')) if p is not None else None for r,p,ok in pairs]
    result['both'] = stats(worst)
    result['exact_and_both_100ms'] = (sum(ok and e<=100 for (_,_,ok),e in zip(pairs,worst))/len(pairs)
                                     if pairs else None)
    return result


def run(built, predictions):
    refs = defaultdict(list)
    index = {(x['video_id'],x['cue']):x for x in read(HERE/'boundaries.jsonl')}
    rows = read(built/'reference/all.jsonl')
    if len(rows)!=1330 or len(index)!=1330:
        raise ValueError('Expected 1330 records')
    for r in rows:
        original = index.pop((r['video_id'],r['cue']))
        if any(r[k]!=v for k,v in original.items()):
            raise ValueError('Changed timing reference')
        if r['audio_start_ms'] is not None:
            refs[r['video_id']].append(r)
    if set(refs)!={p.stem for p in predictions.glob('*.jsonl')}:
        raise ValueError('Provide 11 prediction files, including empty files on failure')
    pairs = []
    for key, group in refs.items():
        group.sort(key=lambda r:r['audio_start_ms'])
        gt = [dict(start=r['audio_start_ms'],end=r['audio_end_ms']) for r in group]
        pred = []
        for p in read(predictions/(key+'.jsonl')):
            if not isinstance(p['text'],str) or not all(type(p[k]) in (float,int) and math.isfinite(p[k])
                                                         for k in ('start','end')) or not 0<=p['start']<p['end']:
                raise ValueError('Invalid prediction: '+key)
            pred.append(dict(start=round(1000*p['start'],5),end=round(1000*p['end'],5),text=p['text']))
        pred.sort(key=lambda p:p['start'])
        matched = align(gt,pred)
        for i,r in enumerate(group):
            p = pred[matched[i]] if i in matched else None
            zh = r['lang'].startswith('zh')
            ok = p is not None and normalize(p['text'],zh)==normalize(''.join(r['lines']),zh)
            pairs.append((r,p,ok))
    result = dict(all_candidates=summarize(pairs),
                  strong_pairs=summarize([x for x in pairs if x[0]['probe_pair']]))
    for edge in ('start','end'):
        result['strong_'+edge] = summarize([x for x in pairs if x[0]['probe_'+edge]])[edge]
    return result


if __name__=='__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('built',type=Path)
    ap.add_argument('predictions',type=Path)
    ap.add_argument('report',type=Path)
    args = ap.parse_args()
    result = run(args.built,args.predictions)
    with args.report.open('x',encoding='utf8') as f:
        json.dump(result,f,indent=2)
    print(json.dumps(result,indent=2))
