"""Regenerable public metadata collector for Code Story with MIK.
Requires yt-dlp (`python -m pip install yt-dlp`). It enumerates the channel Playlists tab,
then expands every playlist without a 50-item cap. Results intentionally retain memberships.
"""
from __future__ import annotations
import json, re, subprocess, sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path(__file__).parents[1]; OUT=ROOT/'src'/'data'; OUT.mkdir(parents=True,exist_ok=True)
CHANNEL='https://www.youtube.com/@codestorywithMIK'
TOPICS=[('Arrays and Hashing',1,['array','hash','subarray','prefix sum']),('Two Pointers',2,['two pointer']),('Sliding Window',3,['sliding window']),('Binary Search',4,['binary search','search in rotated']),('Sorting and Intervals',6,['interval','sort']),('Strings',7,['string','palindrome']),('Linked Lists',8,['linked list']),('Stack and Monotonic Stack',9,['stack','parentheses']),('Recursion and Backtracking',10,['recursion','backtracking','combination','permutation','subset']),('Trees and Binary Trees',11,['tree','binary tree']),('Binary Search Trees',12,['bst','binary search tree']),('Graphs',13,['graph','bfs','dfs']),('Dynamic Programming',14,['dynamic programming','dp']),('Greedy Algorithms',15,['greedy']),('Heap and Priority Queue',16,['heap','priority queue']),('Disjoint Set Union',17,['union find','disjoint']),('Topological Sorting',18,['topological']),('Tries',19,['trie']),('Bit Manipulation',20,['bit']),('Matrix Problems',21,['matrix','grid']),('Advanced Graph Algorithms',22,['dijkstra','bellman','floyd'])]
def ytdlp(url):
    p=subprocess.run([sys.executable,'-m','yt_dlp','--flat-playlist','--dump-single-json','--no-warnings',url],capture_output=True,text=True,check=True)
    return json.loads(p.stdout)
def clean(x): return x if isinstance(x,dict) else {}
def classify(title, playlist):
    text=(title+' '+playlist).lower(); matches=[n for n,_,ks in TOPICS if any(k in text for k in ks)]
    return matches or ['Unclassified']
def lc(title):
    # A number is not a LeetCode slug. Leave it blank rather than manufacture URLs.
    return ''
def main():
    playlists_meta=ytdlp(CHANNEL+'/playlists')
    candidates=[clean(x) for x in playlists_meta.get('entries',[]) if clean(x).get('id')]
    playlists=[]; memberships=[]; videos={}; unavailable=[]
    for pi,p in enumerate(candidates):
        pid=str(p['id']); name=p.get('title') or 'Untitled playlist'; url=f'https://www.youtube.com/playlist?list={pid}'
        try: full=ytdlp(url); entries=[clean(x) for x in full.get('entries',[])]
        except Exception as e: playlists.append({'id':pid,'name':name,'url':url,'position':pi,'error':str(e)}); continue
        playlists.append({'id':pid,'name':name,'url':url,'position':pi,'videoCount':len(entries)})
        for pos,e in enumerate(entries):
            vid=str(e.get('id') or '')
            if not vid: unavailable.append({'playlistId':pid,'position':pos,'title':e.get('title','[unavailable]')}); continue
            title=e.get('title') or '[Unavailable video]'; vurl=f'https://www.youtube.com/watch?v={vid}'
            topics=classify(title,name)
            videos.setdefault(vid,{'id':vid,'title':title,'url':vurl,'thumbnail':f'https://i.ytimg.com/vi/{vid}/hqdefault.jpg','topics':topics,'patterns':[],'leetcodeUrl':lc(title),'playlistMemberships':[]})
            videos[vid]['playlistMemberships'].append({'playlistId':pid,'playlistName':name,'position':pos})
            memberships.append({'videoId':vid,'playlistId':pid,'position':pos})
    # Channel uploads are a second inventory source. Only add relevant uploads absent
    # from playlists; playlist memberships above remain untouched.
    try:
        uploads=ytdlp(CHANNEL+'/videos')
        for e in [clean(x) for x in uploads.get('entries',[])]:
            vid=str(e.get('id') or ''); title=e.get('title') or ''
            if not vid or vid in videos or classify(title,'') == ['Unclassified']: continue
            videos[vid]={'id':vid,'title':title,'url':f'https://www.youtube.com/watch?v={vid}','thumbnail':f'https://i.ytimg.com/vi/{vid}/hqdefault.jpg','topics':classify(title,''),'patterns':[],'leetcodeUrl':'','playlistMemberships':[],'source':'individual-upload'}
    except Exception as e:
        playlists.append({'id':'uploads-scan','name':'Individual upload scan unavailable','url':CHANNEL+'/videos','error':str(e)})
    all_videos=list(videos.values()); unclassified=[v['id'] for v in all_videos if v['topics']==['Unclassified']]
    report={'generatedAt':datetime.now(timezone.utc).isoformat(),'source':CHANNEL,'playlistsDiscovered':len(playlists),'videosCollectedIncludingMemberships':len(memberships),'uniqueVideos':len(all_videos),'duplicatePlaylistMemberships':len(memberships)-len(all_videos),'mappedToLeetCode':sum(bool(v['leetcodeUrl']) for v in all_videos),'manualClassificationRequired':len(unclassified),'unavailableDetected':len(unavailable),'limitations':'Public metadata only. Uploads scan is merged when accessible. LeetCode URLs remain empty until a real problem slug can be independently verified; numeric title references alone are not used to invent URLs.'}
    (OUT/'playlists.json').write_text(json.dumps(playlists,indent=2),encoding='utf8')
    (OUT/'problems.json').write_text(json.dumps(all_videos,indent=2),encoding='utf8')
    (OUT/'collection-report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    (OUT/'unclassified.json').write_text(json.dumps([v for v in all_videos if v['id'] in unclassified],indent=2),encoding='utf8')
    print(json.dumps(report,indent=2))
if __name__=='__main__': main()
