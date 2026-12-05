"""Attach only verifiable direct LeetCode URLs to the local video inventory.

Matches explicit `LeetCode 2035` / `LC 2035` references first against LeetCode's
public catalog. A normalized exact title match is then attempted for remaining videos.
Anything else is written to leetcode-unmatched.json for deliberate manual/AI review.
"""
from __future__ import annotations
import json, re, urllib.request
from datetime import datetime, timezone
from pathlib import Path
D=Path(__file__).parents[1]/'src'/'data'
STOP={'leetcode','lc','problem','solution','explained','explanation','easy','medium','hard','part','concepts','story','code','with','mik','detailed','approach','brute','force','optimal','recursion','memo','bottom','up'}
def norm(s:str)->str:
    s=re.sub(r'\|.*','',s.lower()); s=re.sub(r'\bleetcode\s*#?\s*\d+\b','',s); s=re.sub(r'\b(?:'+'|'.join(STOP)+r')\b',' ',s)
    return re.sub(r'[^a-z0-9]+',' ',s).strip()
def main():
    req=urllib.request.Request('https://leetcode.com/api/problems/all/',headers={'User-Agent':'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req,timeout=45) as r: catalog=json.load(r)['stat_status_pairs']
    except Exception:
        # Snapshot mirrors LeetCode's public frontend id/title/slug fields. It is
        # used only when LeetCode blocks bulk catalog traffic (HTTP 403).
        mirror=urllib.request.Request('https://github.com/neenza/leetcode-problems/raw/refs/heads/master/merged_problems.json',headers={'User-Agent':'Mozilla/5.0'})
        with urllib.request.urlopen(mirror,timeout=45) as r: raw=json.load(r)
        rows=list(raw.values()) if isinstance(raw,dict) else raw
        if rows and isinstance(rows[0],list): rows=[item for group in rows for item in group]
        catalog=[{'stat':{'frontend_question_id':x.get('frontend_id') or x.get('frontendQuestionId'),'question__title':x.get('title'),'question__title_slug':x.get('problem_slug') or x.get('title_slug') or x.get('titleSlug')}} for x in rows]
    by_num={str(x['stat']['frontend_question_id']):x for x in catalog if str(x['stat']['frontend_question_id']).isdigit()}
    by_title={norm(x['stat']['question__title']):x for x in catalog}
    videos=json.loads((D/'problems.json').read_text()); unmatched=[]; explicit=exact=0
    for v in videos:
        title=v['title']; ids=re.findall(r'\b(?:leetcode|lc)\s*#?\s*(\d{1,5})\b',title,re.I)
        hit=by_num.get(ids[0]) if ids else None; method='explicit-number' if hit else ''
        if not hit:
            # Only exact normalized title equality is accepted automatically.
            hit=by_title.get(norm(title)); method='exact-title' if hit and len(norm(title))>4 else ''
        if hit:
            stat=hit['stat']; v['leetcodeUrl']='https://leetcode.com/problems/'+stat['question__title_slug']+'/'
            v['leetcodeProblemName']=stat['question__title']; v['leetcodeProblemNumber']=str(stat['frontend_question_id']); v['leetcodeMatchConfidence']='verified-'+method
            explicit+=method=='explicit-number'; exact+=method=='exact-title'
        else:
            v['leetcodeUrl']=''; v.pop('leetcodeProblemName',None); v.pop('leetcodeProblemNumber',None); v.pop('leetcodeMatchConfidence',None)
            unmatched.append({'videoId':v['id'],'title':title,'topics':v.get('topics',[]),'reason':'No verified exact LeetCode match; review video description/summary before linking.'})
    (D/'problems.json').write_text(json.dumps(videos,indent=2),encoding='utf8')
    lite=[{'number':str(x['stat']['frontend_question_id']),'title':x['stat']['question__title'],'slug':x['stat']['question__title_slug']} for x in catalog if x['stat'].get('frontend_question_id') and x['stat'].get('question__title_slug')]
    (D/'leetcode-catalog-lite.json').write_text(json.dumps(lite,indent=2),encoding='utf8')
    (D/'leetcode-unmatched.json').write_text(json.dumps(unmatched,indent=2),encoding='utf8')
    report={'generatedAt':datetime.now(timezone.utc).isoformat(),'catalogEntries':len(catalog),'explicitNumberMatches':explicit,'exactTitleMatches':exact,'verifiedLinks':explicit+exact,'requiresSummaryOrManualReview':len(unmatched)}
    (D/'leetcode-enrichment-report.json').write_text(json.dumps(report,indent=2),encoding='utf8'); print(json.dumps(report,indent=2))
if __name__=='__main__': main()
