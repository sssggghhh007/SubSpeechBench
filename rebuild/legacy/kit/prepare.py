"""Rebuild the reviewed set from exact originals. Python 3.10+, no OCR/ASR."""
from pathlib import Path
import argparse, hashlib, json, re, html, urllib.request, shutil
from urllib.parse import urlparse
HERE=Path(__file__).resolve().parent
def sha(fn):
 h=hashlib.sha256()
 with fn.open('rb') as f:
  for part in iter(lambda:f.read(2**20),b''):h.update(part)
 return h.hexdigest()
def require(ok,msg):
 if not ok: raise ValueError(msg)
def read_cues(fn):
 s=fn.read_text(encoding='utf-8-sig').strip()
 require(s.startswith('WEBVTT'),'Not VTT')
 def ms(t):
  parts=list(map(int,re.split(r'[:.]',t)))
  require(len(parts)==4,t)
  return sum(a*b for a,b in zip(parts,(3600000,60000,1000,1)))
 prev=0;lines=[]
 for i,(a,b,z) in enumerate(re.findall(r'([\d:.]+) --> ([\d:.]+)[^\n]*\n(.*?)(?:\n\n|\Z)',s,re.S),1):
  a,b=ms(a),ms(b)
  words=html.unescape(z.strip()).splitlines()
  require(prev<=a<b and words and not any('<' in w for w in words),f'Invalid cue {i}')
  lines.append(dict(cue=i,start_ms=a,end_ms=b,lines=words));prev=b
 require(lines and len(lines)==s.count('-->'),'incomplete VTT')
 return lines
def get(source,asset,download):
 f=source/asset['filename']
 require(f.name==asset['filename'] and '\\' not in f.name,'unsafe file name')
 if not f.exists() and download:
  url=asset['url']
  require(urlparse(url).scheme=='https' and urlparse(url).hostname in ['upload.wikimedia.org','commons.wikimedia.org'],'domain')
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'NativeSubBench/0.1 (research; https://github.com/sssggghhh007)'}),timeout=60) as r:
   tmp=f.with_suffix(f.suffix+'.partial')
   with tmp.open('xb') as o:shutil.copyfileobj(r,o)
   require(sha(tmp)==asset['sha256'],f'Changed source: {f}')
   tmp.rename(f)
 require(f.is_file() and sha(f)==asset['sha256'],f'Provide matching original: {f}')
 return f
def write_labels(rows,dest):
 data=''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows).encode()
 if dest.exists():require(dest.read_bytes()==data,'existing labels differ; use clean directory')
 else:
  with dest.open('xb') as f:f.write(data)
def run():
 ap=argparse.ArgumentParser()
 ap.add_argument('--source',type=Path,required=True,help='Original files or empty folder with --download')
 ap.add_argument('--out',type=Path,required=True)
 ap.add_argument('--download',action='store_true',help='Fetch allowlisted Commons originals only')
 ap.add_argument('--id',action='append')
 args=ap.parse_args()
 args.source.mkdir(parents=True,exist_ok=True)
 video=args.out/'input';ref=args.out/'reference'
 for folder in (video,ref):folder.mkdir(parents=True,exist_ok=True)
 data=json.loads((HERE/'manifest.json').read_text(encoding='utf8'))
 require(not args.id or set(args.id)<=set(x['id'] for x in data),'Unknown id')
 rows=[]
 for x in data:
  k=x['id']
  if args.id and k not in args.id:continue
  require(k.isdigit(),'id')
  source=get(args.source,x['media'],args.download)
  sub=get(args.source,x['captions'],args.download)
  cues=read_cues(sub)
  require(len(cues)==x['count'] and cues[-1]['end_ms']<=x['duration_ms']+50,'cue range')
  target=video/(k+'.webm')
  if not target.exists():
   tmp=target.with_suffix('.partial')
   with source.open('rb') as a,tmp.open('xb') as b:shutil.copyfileobj(a,b)
   require(sha(tmp)==x['media']['sha256'],'copy failed')
   tmp.rename(target)
  require(sha(target)==x['media']['sha256'],'input differs')
  for c in cues:
   c.update(video_id=k,lang=x['lang'],timing_score=c['cue'] in x['timing_cues'])
  write_labels(cues,ref/(k+'.jsonl'));rows+=cues
  print(k,len(cues),'OK')
 require(len(rows)>0,'empty')
 write_labels(rows,ref/'all.jsonl')
 print(len(rows),'cues;',sum(r['timing_score'] for r in rows),'eligible for timing')
if __name__=='__main__':run()
