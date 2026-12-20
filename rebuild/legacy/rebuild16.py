"""Create offline references and input lists. Never download or modify any media."""
import argparse
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
base = Path(__file__).resolve().parent
if not (base/'kit').is_dir():
    sys.path.insert(0,str(base.parent/'edition2'))
from kit.prepare import get, read_cues, require, sha, write_labels
from local_sources.prepare import parse_track

kit = base / 'kit' if (base / 'kit').is_dir() else base.parent / 'edition2/kit'
shop = 'iCJ7nH5wSiQ'
no_timing = {2,3,18,19,26,31,34,35,40,41,44,45,47,50,52,53,54,66,67,73,74,
             79,98,99,100,105,106,107,110,118,123,126,127,128,129,131,134,
             138,139,150,151,160,161,164,170,181}


def shop_rows(media, tracks):
    catalog = json.loads((base/'local_sources/sources.json').read_text(encoding='utf8'))
    item = next(x for x in catalog if x['id'] == shop)
    video = media / (shop + '.webm')
    require(sha(video) == '449a6b2e68fe1bfa49a74fd232b264884530a923b55e62de5970e8e859b8eb18', 'original required')
    require(item['publisher_reference_sha1'] == '63f18c3d4945a995bc5d0cb209a97f608749223c', 'wrong track')
    raw = parse_track(tracks / (shop + '.zh-Hans.vtt'), item)
    require(len(raw) == 181, 'source count')
    rows, ignore = [], []
    for n, r in enumerate(raw, 1):
        a, b = r['start_ms'], r['end_ms']
        require(0 <= a < b <= 335261 and (n == 1 or a >= raw[n-2]['end_ms']), 'bad timing')
        require(len(r['lines']) == 1 and r['lines'][0].strip(), 'layout')
        if n == 124:
            require((a,b) == (238020,240047), 'wrong exclusion')
            ignore.append(dict(video_id=shop, source_cue=n, start_ms=raw[n-2]['end_ms'],
                               end_ms=raw[n]['start_ms'], reason='publisher_screen_mismatch'))
        elif n in (7,148):
            last = rows[-1]
            require(last['cue'] == n-1 and last['end_ms'] == a and last['lines'] == r['lines'], 'join')
            last['end_ms'] = b
            last['source_cues'].append(n)
        else:
            rows.append(dict(cue=n, start_ms=a, end_ms=b, lines=r['lines'], video_id=shop,
                             lang='zh-Hans', timing_score=n not in no_timing, source_cues=[n]))
    require(len(rows)==178 and sum(r['timing_score'] for r in rows)==132, 'counts')
    return video, rows, ignore


def reviewed_rows(k, media, tracks):
    rule=json.loads((base/'timing16.json').read_text(encoding='utf8'))[k]
    duration,count=rule['duration'],rule['count']
    exclude=set(rule['exclude']) | set(rule['blank'])
    no_time=set(rule['no_time']) | set(range(1,rule['before']+1))
    require(exclude <= no_time <= set(range(1,count+1)), 'invalid review mask')
    catalog=json.loads((base/'local_sources/sources.json').read_text(encoding='utf8'))
    item=next(x for x in catalog if x['id']==k)
    video=media/(k+'.webm')
    require(sha(video)==rule['sha256'],'wrong original '+k)
    require(item['publisher_reference_sha1']==rule['track'],'wrong publisher track')
    raw=parse_track(tracks/item['publisher_reference_filename'],item)
    require(len(raw)==count, 'bad diagnostic mapping')
    rows=[]
    for n,r in enumerate(raw,1):
        a,b=r['start_ms'],r['end_ms']
        require(0<=a<b<=duration and (n==1 or a>=raw[n-2]['end_ms']), 'bad source timing')
        if n in rule['blank']:
            require(not ''.join(r['lines']).strip(),'expected blank')
            continue
        require(len(r['lines'])==1 and r['lines'][0].strip(),'bad layout')
        if n not in exclude:
            rows.append(dict(cue=n,start_ms=a,end_ms=b,lines=r['lines'],video_id=k,
                             lang='zh-Hans',timing_score=n not in no_time,source_cues=[n]))
    ignore=[]
    for first in sorted(exclude):
        if first-1 in exclude:continue
        last=first
        while last+1 in exclude:last+=1
        ignore.append(dict(video_id=k,source_cues=list(range(first,last+1)),
                           start_ms=raw[first-2]['end_ms'] if first>1 else 0,
                           end_ms=raw[last]['start_ms'] if last<count else duration,
                           reason='empty_track' if first in rule['blank'] else 'publisher_screen_mismatch'))
    require(len(rows)==count-len(exclude) and sum(r['timing_score'] for r in rows)==rule['expected'],'review counts')
    return video,rows,ignore,duration


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ['media','tracks','out']:
        ap.add_argument('--'+name, required=True, type=Path)
    ap.add_argument('--base-media', type=Path)
    ap.add_argument('--base-tracks', type=Path)
    a = ap.parse_args()
    require(not a.out.exists(), 'use new output directory')
    require(bool(a.base_media) == bool(a.base_tracks), 'specify both base directories or neither')
    files, labels, duration = [], [], 0
    if a.base_media:
        for x in json.loads((kit/'manifest.json').read_text(encoding='utf8')):
            video = get(a.base_media, x['media'], False)
            rows = read_cues(get(a.base_tracks, x['captions'], False))
            require(len(rows)==x['count'], 'base track count')
            for r in rows:
                r.update(video_id=x['id'], lang=x['lang'], timing_score=r['cue'] in x['timing_cues'])
            files.append(dict(video_id=x['id'], file=str(video.resolve())))
            labels.extend(rows)
            duration += x['duration_ms']
    video, rows, ignore = shop_rows(a.media, a.tracks)
    files.append(dict(video_id=shop, file=str(video.resolve())))
    labels.extend(rows)
    duration += 335261
    for k in json.loads((base/'timing16.json').read_text(encoding='utf8')):
        video, rows, ignored, length=reviewed_rows(k,a.media,a.tracks)
        files.append(dict(video_id=k,file=str(video.resolve())))
        labels.extend(rows)
        ignore.extend(ignored)
        duration+=length
    stats = dict(videos=len(files), duration_ms=duration, text=len(labels),
                 timing=sum(r['timing_score'] for r in labels),
                 coverage_ms=sum(r['end_ms']-r['start_ms'] for r in labels))
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=a.out.parent) as tmp:
        stage = Path(tmp)/'bench'
        ref = stage/'reference'
        ref.mkdir(parents=True)
        write_labels(files, stage/'inputs.jsonl')
        write_labels(labels, ref/'all.jsonl')
        write_labels(ignore, ref/'ignore.jsonl')
        for entry in files:
            k = entry['video_id']
            write_labels([r for r in labels if r['video_id']==k], ref/(k+'.jsonl'))
        (stage/'summary.json').write_text(json.dumps(stats,indent=2),encoding='utf8')
        stage.rename(a.out)
    print(stats)


if __name__ == '__main__':
    main()
