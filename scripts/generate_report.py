import json
from pathlib import Path
from datetime import datetime, timezone
D=Path(__file__).parents[1]/'src'/'data'; v=json.loads((D/'problems.json').read_text()); p=json.loads((D/'playlists.json').read_text())
members=sum(len(x.get('playlistMemberships',[])) for x in v)
r={'generatedAt':datetime.now(timezone.utc).isoformat(),'source':'https://www.youtube.com/@codestorywithMIK','playlistsDiscovered':len(p),'videosCollectedIncludingMemberships':members,'uniqueVideos':len(v),'duplicatePlaylistMemberships':members-sum(bool(x.get('playlistMemberships')) for x in v),'mappedToLeetCode':sum(bool(x.get('leetcodeUrl')) for x in v),'manualClassificationRequired':sum(x.get('topics')==['Unclassified'] for x in v),'unavailableDetected':0,'limitations':'Public inventory derived with yt-dlp. Individual DSA uploads outside playlists are retained with an empty membership. LeetCode links are intentionally empty unless independently verified.'}
(D/'collection-report.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
