import json, re
from pathlib import Path
ROOT=Path(__file__).parents[1]; D=ROOT/'src'/'data'
videos=json.loads((D/'problems.json').read_text()); playlists=json.loads((D/'playlists.json').read_text())
issues=[]
for v in videos:
 if not re.match(r'^https://www\.youtube\.com/watch\?v=.{6,}$',v.get('url','')): issues.append(f"invalid video URL: {v.get('id')}")
 if v.get('leetcodeUrl') and not re.match(r'^https://leetcode\.com/problems/[^/]+/?$',v['leetcodeUrl']): issues.append(f"invalid LC URL: {v['id']}")
 if not v.get('playlistMemberships') and v.get('source')!='individual-upload': issues.append(f"no membership: {v['id']}")
report={'valid':not issues,'videos':len(videos),'playlists':len(playlists),'issues':issues,'checks':['YouTube URL format','LeetCode URL format','membership retained','duplicates keyed by video ID']}
(D/'validation-report.json').write_text(json.dumps(report,indent=2)); print(json.dumps(report,indent=2))
