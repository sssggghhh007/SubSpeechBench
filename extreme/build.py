"""Build the Extreme v2 track from the unmodified 2.0 reconstruction."""
import argparse
import hashlib
import json
import subprocess
import tempfile
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
FONT = 'NotoSansCJK-Bold.ttc'
FONT_SHA = 'faa5f3656a78b2e2d450d27fe8382c778bc2b6bb5ea29c986664a6a435056ceb'
FONT_URL = 'https://raw.githubusercontent.com/notofonts/noto-cjk/Sans2.004/Sans/OTC/' + FONT
REF_SHA = '7b9c7f3295764e21c41e7710fd2068ab2cccb27d3c972e31fbc81cfa2f0a7674'
ids = json.loads((HERE/'selection.json').read_bytes())['ids']
labels={'zh-Hans':['高清重播','本期看点','节目预告','资讯速递'],
        'zh-Hant':['經典重播','本集精選','節目預告','即時資訊'],
        'de':['RÜCKBLICK','JETZT IM TV','NACHRICHTEN','IM GESPRÄCH'],
        'ko':['다시 보기','오늘의 이야기','다음 방송','실시간 뉴스'],
        'en':['ON AIR','UP NEXT','WEEKLY REPORT','REPLAY']}

def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def rows(path):
    return [json.loads(line) for line in path.read_bytes().splitlines() if line.strip()]


def dump(path, data):
    with path.open("x", encoding="utf8", newline="\n") as f:
        for obj in data:
            print(json.dumps(obj, ensure_ascii=False), file=f)


def check_refs(labels, ignored):
    def canonical(records):
        return sorted([[r["video_id"], r["start_ms"], r["end_ms"],
                        r.get("lines"), r.get("timing_score")] for r in records])
    payload = json.dumps([canonical(labels), canonical(ignored)], sort_keys=True)
    if hashlib.sha256(payload.encode()).hexdigest() != REF_SHA:
        raise ValueError("Reference mismatch: rebuild from verified 2.0 sources")


def probe(path, stream):
    fields = "pts_time,data_hash" if stream == "a" else "pts_time"
    args = ["ffprobe", "-v", "error", "-select_streams", stream + ":0",
            "-show_packets", "-show_entries", "packet=" + fields, "-of", "json"]
    if stream == "a":
        args += ["-show_data_hash", "sha256"]
    packets = json.loads(subprocess.check_output([*args, str(path)]))["packets"]
    pts = [round(float(p["pts_time"]) * 1_000_000) for p in packets]
    if not pts:
        raise ValueError(f"No {stream} packets: {path}")
    if stream == "v":
        return sorted(pts), None  # Presentation order, not B-frame decode order.
    digest = hashlib.sha256()
    for p in packets:
        digest.update(p["data_hash"].encode("ascii"))
    return pts, digest.hexdigest()


def verify(src, dest):
    stats = {}
    for stream in ("v", "a"):
        a, before = probe(src, stream)
        b, after = probe(dest, stream)
        if len(a) != len(b) or before != after:
            raise ValueError(f"{dest.name}: {stream} packet count or sound changed: {len(a)} -> {len(b)}")
        drift = max(abs(x - y) for x, y in zip(a, b))
        if drift > 1000:
            raise ValueError(f"{dest.name}: {stream} PTS changed by {drift} us")
        stats[stream] = dict(packets=len(b), max_pts_error_us=drift, start_us=b[0])
    stats["audio_payload_sha256"] = after
    return stats


def filters(j):
    k=ids.index(j['id'])
    # Low-resolution rebroadcast, including pre-existing SD TV sources.
    h=288 if j['lang']=='de' else (324 if k%2 else 360)
    w=h*16//9
    words=labels[j['lang']]
    font=FONT
    fs=[f'scale={w}:{h}:flags=bicubic', 'setsar=1','format=yuv420p',
        'eq=contrast=0.84:saturation=0.68:brightness=0.025',
        'gblur=sigma=0.42:steps=1']
    def txt(text,x,y,sz,alpha,color='white',on='1',box=0):
        options=f"drawtext=fontfile={font}:text='{text}':fontsize={int(h*sz)}:fontcolor={color}@{alpha}:borderw=1:bordercolor=black@0.46:x='{x}':y='{y}':enable='{on}'"
        if box: options+=f':box=1:boxcolor=0x10243C@{box}:boxborderw=2'
        fs.append(options)
    txt('STUDIO  08  HD','w-tw-9','h*.055',.053,.87,box=.43)
    txt('ARCHIVE  /  2026','w*.08+w*.45*abs(sin(t/19))','h*(.32+.30*abs(cos(t/14)))',.064,.23)
    txt(words[0],'9','h*.80',.041,.79,'0xFFE077','lt(mod(t,11),7)',.37)
    txt(words[1]+'  07','w-tw-5','h*.862',.043,.68,'white','between(mod(t,13),4,10)')
    txt(words[2]+'   |   18.30   +   '+words[3]+'   4K   03 / 12','w-mod(t*54,w+tw)','h*.946',.039,.86,'0xFFF3CB','lt(mod(t,19),13)',.44)
    txt(words[3]+'   24','(w-tw)/2','h*.739',.048,.88,'white','between(mod(t,17),8,13)',.52)
    txt('REVIEW  0038','w-mod(74*t,w+tw)','h*.888',.054,.33,'white','between(mod(t,23),12,19)')
    fs.append(f'noise=alls=5:allf=t+u:all_seed={3450+k}')
    return ','.join(fs),h,33+(k%3)

def render(src, dest, key, lang, folder):
    vf, height, crf = filters({'id': key, 'lang': lang})
    args = ['ffmpeg', '-nostdin', '-loglevel', 'error', '-xerror', '-threads', '3',
            '-filter_threads', '2', '-copyts', '-i', str(src), '-map', '0:v:0', '-map', '0:a:0',
            '-map_metadata', '-1', '-map_chapters', '-1', '-vf', vf,
            '-fps_mode', 'passthrough', '-enc_time_base', '1:1000', '-c:v', 'libx264',
            '-threads', '3', '-preset', 'veryfast', '-crf', str(crf), '-g', '100', '-bf', '0',
            '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-avoid_negative_ts', 'disabled', '-n', str(dest)]
    subprocess.run(args, cwd=folder, check=True)
    return dict(height=height, crf=crf, checks=verify(src, dest))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('rebuilt', type=Path)
    ap.add_argument('out', type=Path)
    ap.add_argument('--font', type=Path, help='Offline copy of ' + FONT)
    a = ap.parse_args()
    out = a.out.resolve()
    originals = rows(a.rebuilt/'inputs.jsonl')
    files = {x['video_id']:Path(x['file']).resolve() for x in originals}
    meta = {x['video_id']:x for x in rows(HERE.parent/'manifest.jsonl')}
    if len(originals)!=29 or set(files)!=set(meta) or len(set(ids))!=16 or len(ids)!=16:
        raise ValueError('Expected the original 29 inputs and the Extreme v2 selection')
    refs, gaps = [[r for r in rows(a.rebuilt/'reference'/name) if r['video_id'] in ids]
                  for name in ('all.jsonl','ignore.jsonl')]
    check_refs(refs, gaps)
    out.mkdir(parents=True, exist_ok=True)
    if (out/'COMPLETE.json').exists():
        raise FileExistsError('Already complete; use a fresh output directory')
    (out/'input').mkdir(exist_ok=True)
    (out/'checks').mkdir(exist_ok=True)
    font = out/FONT
    if not font.exists():
        local = a.font or Path('/usr/share/fonts/opentype/noto')/FONT
        if a.font or local.is_file():
            data = local.read_bytes()
        else:
            with urllib.request.urlopen(FONT_URL, timeout=120) as response:
                data = response.read()
        if hashlib.sha256(data).hexdigest()!=FONT_SHA:
            raise ValueError('Wrong font; see --font')
        with font.open('xb') as f:
            f.write(data)
    if sha(font)!=FONT_SHA:
        raise ValueError('Font mismatch')
    inputs = []
    for key in ids:
        src = files[key]
        target = out/'input'/(key+'.mkv')
        record = out/'checks'/(key+'.json')
        source_sha = meta[key]['video_sha256']
        if sha(src)!=source_sha:
            raise ValueError('Original video mismatch: '+key)
        print('Extreme v2:', key, flush=True)
        if record.exists():
            saved = json.loads(record.read_bytes())
            if (saved['recipe']!=sha(Path(__file__)) or saved['sha256']!=sha(target)
                    or saved['source_sha']!=source_sha):
                raise ValueError('Checkpoint mismatch: '+key)
        else:
            if target.exists():
                raise FileExistsError(target)
            with tempfile.TemporaryDirectory(dir=out) as tmp:
                p = Path(tmp)/target.name
                info = render(src,p,key,meta[key]['lang'],out)
                info.update(recipe=sha(Path(__file__)),sha256=sha(p),source_sha=source_sha)
                p.rename(target)
                record.write_text(json.dumps(info,indent=2),encoding='utf8')
        inputs.append(dict(video_id=key,file=str(target)))
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        stage = Path(tmp)
        (stage/'reference').mkdir()
        dump(stage/'reference/all.jsonl',refs)
        dump(stage/'reference/ignore.jsonl',gaps)
        dump(stage/'inputs.jsonl',inputs)
        for file in ('reference','inputs.jsonl'):
            (stage/file).rename(out/file)
    (out/'COMPLETE.json').write_text(json.dumps(dict(track='extreme-v2',ids=ids)),encoding='utf8')


if __name__ == '__main__':
    main()
