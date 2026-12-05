# DSA Revise

A dark-mode DSA revision dashboard built around the public video catalogue of [Code Story with MIK](https://www.youtube.com/@codestorywithMIK). Browse interview patterns, open verified LeetCode problems, track progress locally, and maintain a focused revision queue.

## Highlights

- 1,088 indexed public channel videos, including playlist and relevant standalone uploads
- 20 discovered playlists with original ordering and duplicate memberships preserved
- 827 verified direct LeetCode links from explicit problem numbers or exact titles
- Priority-based DSA learning path, global search, filters, bookmarks, and revision queue
- Persistent statuses: Not Started, Attempted, Solved, and Needs Revision
- A four-step per-problem checklist that shows exactly where you left off
- Notes, approaches, complexity, solution-watched state, and bookmarks stored locally
- Responsive React application with no backend requirement

## Tech stack

- React, TypeScript, Vite, Lucide React
- Static JSON dataset and browser `localStorage`
- Python + `yt-dlp` for regenerable YouTube collection and evidence enrichment

## Run locally

Prerequisites: Node.js 20+ and Python 3.10+.

```powershell
npm.cmd install
npm.cmd run dev
```

Vite prints the local URL. Progress is saved in the same browser and survives refreshes.

Create a production build:

```powershell
npm.cmd run build
```

The compiled static site is written to `dist/`.

## Dataset

Generated catalogue files live in `src/data/`.

| File | Purpose |
| --- | --- |
| `problems.json` | Unique videos, topics, memberships, and verified LeetCode links |
| `playlists.json` | Playlist metadata and original order |
| `collection-report.json` | Inventory counts and collection limitations |
| `validation-report.json` | URL, duplicate, and membership validation results |
| `leetcode-unmatched.json` | Videos intentionally left without unverified links |
| `leetcode-ai-review-queue.json` | Evidence-based candidate links requiring review |

## Regenerate data

Install the collector once:

```powershell
python -m pip install --user yt-dlp
```

Then regenerate and validate:

```powershell
npm.cmd run collect
npm.cmd run enrich-leetcode
npm.cmd run report
npm.cmd run validate-data
```

The collector enumerates channel playlists and expands them without an artificial 50-video cap. It retains memberships when one video belongs to multiple playlists.

## Evidence-based matching

For videos without an explicit LeetCode number, collect public evidence in small restartable batches and produce a review queue:

```powershell
python scripts/collect_video_evidence.py --limit 20
python scripts/score_evidence_candidates.py
```

Evidence may include video description, up to 40 public comments, caption metadata, and an English auto-transcript when YouTube permits retrieval. YouTube can rate-limit captions or comments; failures are retained as limitations. Candidate links are never automatically published unless they pass verified number or exact-title matching.

## Deployment

The app is static and deployable to Vercel, Netlify, Cloudflare Pages, GitHub Pages, or another static host. `vercel.json` includes the single-page-app rewrite for Vercel.

```powershell
npm.cmd run build
```

Deploy the generated `dist/` directory.

## Structure

```text
src/
  data/                         Generated catalogue and reports
  main.tsx                      Dashboard UI and local progress store
  styles.css                    Responsive visual system
scripts/
  collect_youtube_data.py       Public channel and playlist collector
  enrich_leetcode_links.py      Verified LeetCode resolver
  collect_video_evidence.py     Public transcript/comment metadata collector
  score_evidence_candidates.py  Candidate review queue generator
  validate_dataset.py           Dataset integrity checks
```

## Privacy and limitations

- Personal study progress stays in browser localStorage and is never uploaded by the app.
- Public channel metadata changes over time; rerun collection periodically.
- Direct LeetCode links are deliberately blank when confidence is insufficient.
