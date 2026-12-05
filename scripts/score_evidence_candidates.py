"""Create transparent candidate LeetCode matches from title + collected evidence.
This is deliberately a review queue; it never auto-writes a weak match to problems.json.
"""
from __future__ import annotations
import json,re
from difflib import SequenceMatcher
from pathlib import Path
D=Path(__file__).parents[1]/'src'/'data'
def norm(s): return re.sub(r'[^a-z0-9 ]',' ',s.lower())
def main():
 evidence=json.loads((D/'video-evidence.json').read_text()) if (D/'video-evidence.json').exists() else {}
 catalog=json.loads((D/'leetcode-catalog-lite.json').read_text()); videos={v['id']:v for v in json.loads((D/'problems.json').read_text())}
 out=[]
 for vid,e in evidence.items():
  if vid not in videos or videos[vid].get('leetcodeUrl'): continue
  hay=norm(videos[vid]['title']+' '+e.get('description','')+' '+' '.join(e.get('comments',[]))+' '+e.get('transcript',''))
  scored=[]
  for q in catalog:
   title=norm(q['title']); score=SequenceMatcher(None,norm(videos[vid]['title']),title).ratio()
   if title in hay: score=max(score,.88)
   if score>=.45: scored.append((round(score,3),q))
  scored.sort(key=lambda x:x[0],reverse=True)
  out.append({'videoId':vid,'videoTitle':videos[vid]['title'],'evidenceStatus':e.get('evidenceStatus'),'candidates':[{'confidence':s,'leetcodeNumber':q['number'],'leetcodeTitle':q['title'],'leetcodeUrl':'https://leetcode.com/problems/'+q['slug']+'/'} for s,q in scored[:5]],'decision':'review-required'})
 (D/'leetcode-ai-review-queue.json').write_text(json.dumps(out,indent=2),encoding='utf8');print(f'created {len(out)} review items')
if __name__=='__main__':main()
