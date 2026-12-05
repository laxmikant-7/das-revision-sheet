"""Collect public evidence for unresolved videos, in small restartable batches.
Uses yt-dlp metadata, available English captions/auto-captions, and public comments
when supported by YouTube. It never downloads video media. Evidence is cached locally.
"""
from __future__ import annotations
import argparse,json,re
from pathlib import Path
from yt_dlp import YoutubeDL
D=Path(__file__).parents[1]/'src'/'data'; CACHE=D/'video-evidence.json'; SUBS=D/'.evidence-subs'; SUBS.mkdir(exist_ok=True)
def text_from_vtt(s:str)->str:
    lines=[]
    for line in s.splitlines():
        if '-->' not in line and not re.match(r'^\d+$',line.strip()) and not line.startswith('WEBVTT'):
            line=re.sub(r'<[^>]+>','',line).strip()
            if line and (not lines or line!=lines[-1]): lines.append(line)
    return ' '.join(lines)[:24000]
def main():
 p=argparse.ArgumentParser();p.add_argument('--limit',type=int,default=20);p.add_argument('--video-id');a=p.parse_args()
 unresolved=json.loads((D/'leetcode-unmatched.json').read_text()); targets=[x['videoId'] for x in unresolved]
 if a.video_id: targets=[a.video_id]
 cache=json.loads(CACHE.read_text()) if CACHE.exists() else {}
 opts={'skip_download':True,'quiet':True,'no_warnings':True,'noplaylist':True,'getcomments':True,'extractor_args':{'youtube':{'max_comments':['40','all','all','all']}},'writesubtitles':True,'writeautomaticsub':True,'subtitleslangs':['en','en-US','en-GB'],'subtitlesformat':'vtt','outtmpl':str(SUBS/'%(id)s.%(ext)s')}
 for vid in [x for x in targets if x not in cache][:a.limit]:
  try:
   with YoutubeDL(opts) as y: info=y.extract_info('https://www.youtube.com/watch?v='+vid,download=True)
   comments=[x.get('text','') for x in (info.get('comments') or [])[:40] if x.get('text')]
   captions=list((info.get('subtitles') or {}).keys()); auto=list((info.get('automatic_captions') or {}).keys())
   vtts=list(SUBS.glob(vid+'*.vtt')); transcript=text_from_vtt(vtts[0].read_text(encoding='utf8',errors='ignore')) if vtts else ''
   cache[vid]={'videoId':vid,'title':info.get('title'),'description':info.get('description','')[:12000],'comments':comments,'captionLanguages':captions,'autoCaptionLanguages':auto,'transcript':transcript,'evidenceStatus':'transcript-collected' if transcript else 'metadata-collected'}
  except Exception as e: cache[vid]={'videoId':vid,'evidenceStatus':'unavailable','error':str(e)[:300]}
 CACHE.write_text(json.dumps(cache,indent=2),encoding='utf8');print(f'cached {len(cache)} records')
if __name__=='__main__':main()
