# kook-media

Public image host + publisher for Instagram @kook_kook.zip.

- `posts/NNN/` — carousel JPEGs (1080x1350) + `caption.txt`
- `queue.json` — publish schedule (KST)
- `tools/publish.py check | post NNN [--dry]` — needs env `IG_ACCESS_TOKEN`
- Images are served from the `media` branch via raw.githubusercontent.com.
