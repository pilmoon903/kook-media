#!/usr/bin/env python3
"""Weekly insights report for @kook_kook.zip.
  python3 tools/insights.py [days=7]   -> prints a markdown table and appends to reports/insights.md
Metrics per post: reach, views, likes, comments, shares, saved, sends-per-reach (shares/reach),
avg reel watch time (s). Needs IG_ACCESS_TOKEN."""
import os, sys, json, datetime as dt, urllib.request, urllib.parse
T = os.environ["IG_ACCESS_TOKEN"]; U = os.environ.get("IG_USER_ID", "17841423400224093")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def g(path, **q):
    q["access_token"] = T
    with urllib.request.urlopen(f"https://graph.facebook.com/v23.0/{path}?" + urllib.parse.urlencode(q)) as r:
        return json.load(r)

def main(days=7):
    now = dt.datetime.now(dt.timezone.utc)
    since = now - dt.timedelta(days=days)
    acct = g(U, fields="followers_count,media_count")
    rows = []
    for x in g(f"{U}/media", fields="id,media_product_type,timestamp,caption,permalink", limit=50)["data"]:
        ts = dt.datetime.strptime(x["timestamp"], "%Y-%m-%dT%H:%M:%S%z")
        if ts < since: continue
        reel = x["media_product_type"] == "REELS"
        met = "reach,views,likes,comments,shares,saved" + (",ig_reels_avg_watch_time" if reel else "")
        m = {i["name"]: i["values"][0]["value"] for i in g(f"{x['id']}/insights", metric=met)["data"]}
        title = (x.get("caption") or "").split("\n")[0][:40]
        rows.append(dict(date=(ts + dt.timedelta(hours=9)).strftime("%m/%d"), type="릴스" if reel else "캐러셀",
                         title=title, link=x["permalink"], **m))
    rows.sort(key=lambda r: r["date"])
    out = [f"## {(now + dt.timedelta(hours=9)).strftime('%Y-%m-%d')} 주간 리포트 (최근 {days}일)",
           f"팔로워 {acct['followers_count']} · 게시물 {acct['media_count']}", "",
           "| 날짜 | 형식 | 게시물 | 도달 | 조회 | 좋아요 | 댓글 | 공유 | 저장 | 공유율 | 평균 시청(초) |",
           "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in rows:
        sr = f"{100*r['shares']/r['reach']:.1f}%" if r.get("reach") else "-"
        wt = f"{r['ig_reels_avg_watch_time']/1000:.1f}" if "ig_reels_avg_watch_time" in r else "-"
        out.append(f"| {r['date']} | {r['type']} | [{r['title']}]({r['link']}) | {r.get('reach',0)} | {r.get('views',0)} | "
                   f"{r.get('likes',0)} | {r.get('comments',0)} | {r.get('shares',0)} | {r.get('saved',0)} | {sr} | {wt} |")
    text = "\n".join(out) + "\n"
    print(text)
    os.makedirs(os.path.join(ROOT, "reports"), exist_ok=True)
    with open(os.path.join(ROOT, "reports", "insights.md"), "a") as f: f.write(text + "\n")

if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 7)
