#!/usr/bin/env python3
"""Insights for @kook_kook.zip.
  python3 tools/insights.py [days=7]        # markdown table, appended to reports/insights.md
  python3 tools/insights.py [days] --print  # same, without writing anything
  python3 tools/insights.py --json          # daily: refresh reports/metrics.json only
Also refreshes reports/metrics.json: latest numbers per post plus `at72h`, the first reading taken 72 h or
more after posting. Compare posts on settled ones (72 h) only; ratios of posts under 100 reach are a hint."""
import datetime as dt, json, os, statistics as st, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sched
from igapi import ApiError, call, ig_user_id, redact, ROOT

KST = dt.timedelta(hours=9)
JS = os.path.join(ROOT, "reports", "metrics.json")


def reel_len(no):
    p = os.path.join(ROOT, "reels", str(no), "reel.mp4")
    if not no or not os.path.exists(p): return None
    try: return round(float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p])), 1)
    except (OSError, ValueError, subprocess.CalledProcessError): return None


def pct(a, b): return round(100 * a / b, 1) if a is not None and b else None


def collect(now):
    old = json.load(open(JS, encoding="utf-8"))["posts"] if os.path.exists(JS) else {}
    by = {x["media_id"]: x for x in sched.load() if x.get("media_id")}
    posts = {}
    for m in call("GET", f"{ig_user_id()}/media", fields="id,media_product_type,timestamp,caption,permalink", limit=100)["data"]:
        ts = dt.datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z"); reel = m["media_product_type"] == "REELS"
        met = "reach,views,likes,comments,shares,saved" + (",ig_reels_avg_watch_time" if reel else ",follows,profile_visits")
        try: v = {i["name"]: i["values"][0]["value"] for i in call("GET", f"{m['id']}/insights", metric=met)["data"]}
        except ApiError as e:   # one post without numbers must not cost the others theirs
            if e.pause_kind: raise
            print("NO_INSIGHTS", m["permalink"], redact(e)[:160])
            if m["id"] in old: posts[m["id"]] = old[m["id"]]
            continue
        x = by.get(m["id"], {})
        r = dict(no=x.get("no"), ko=x.get("ko"), arm=x.get("arm"), type="reel" if reel else "carousel",
                 posted=(ts + KST).strftime("%Y-%m-%d %H:%M"), age_h=round((now - ts).total_seconds() / 3600),
                 title=(m.get("caption") or "").split("\n")[0][:60], link=m["permalink"], **v)
        if reel:
            r["watch_s"] = round(r.pop("ig_reels_avg_watch_time", 0) / 1000, 1)
            r["len_s"] = reel_len(r["no"]) or (old.get(m["id"]) or {}).get("len_s")
            try: r["skip_pct"] = round(call("GET", f"{m['id']}/insights", metric="reels_skip_rate")["data"][0]["values"][0]["value"], 1)
            except (ApiError, LookupError, TypeError): r["skip_pct"] = None   # share of plays left within 3 s; separate call, may be missing
            r["watch_pct"] = pct(r["watch_s"], r["len_s"])
        r["share_pct"], r["save_pct"] = pct(r.get("shares"), r.get("reach")), pct(r.get("saved"), r.get("reach"))
        r["at72h"] = (old.get(m["id"]) or {}).get("at72h")
        if now - ts >= dt.timedelta(hours=72) and not r["at72h"]:
            r["at72h"] = {k: r.get(k) for k in ("age_h", "reach", "shares", "saved", "watch_s", "skip_pct")}
        posts[m["id"]] = r
    return {**{k: v for k, v in old.items() if k not in posts}, **posts}   # keep posts past the 100-post window


def main(days=7, write=True, table=True):
    now = dt.datetime.now(dt.timezone.utc); day = (now + KST).strftime("%Y-%m-%d")
    a = call("GET", ig_user_id(), fields="followers_count,media_count"); posts = collect(now)
    f = lambda x, s="": "-" if x is None else f"{x}{s}"
    out = [f"## {day} 주간 리포트 (최근 {days}일)", f"팔로워 {a['followers_count']} · 게시물 {a['media_count']}", "",
           "| 날짜 | 형식 | 게시물 | 도달 | 조회 | 좋아요 | 댓글 | 공유 | 저장 | 공유율 | 저장률 | 평균 시청(초) | 시청/길이 | 72h |",
           "|" + " --- |" * 14]
    for r in sorted(posts.values(), key=lambda r: r["posted"]):
        if r["age_h"] > days * 24: continue
        out.append(f"| {r['posted'][5:10]} | {'릴스' if r['type'] == 'reel' else '캐러셀'} | [{r['ko'] or r['title']}]({r['link']}) | "
                   + " | ".join(f(r.get(k)) for k in ("reach", "views", "likes", "comments", "shares", "saved"))
                   + f" | {f(r['share_pct'], '%')} | {f(r['save_pct'], '%')} | {f(r.get('watch_s'))} | {f(r.get('watch_pct'), '%')} | {'O' if r['age_h'] >= 72 else '이전'} |")
    done = [r for r in posts.values() if r["type"] == "reel" and r["age_h"] >= 72]
    if done: out += ["", f"72시간 지난 릴스 {len(done)}편 도달 중앙값 {st.median(r['reach'] for r in done):g}"]
    text = "\n".join(out) + "\n"
    if table: print(text)
    if not write: return
    os.makedirs(os.path.dirname(JS), exist_ok=True)
    hist = json.load(open(JS, encoding="utf-8")).get("followers", {}) if os.path.exists(JS) else {}
    hist[day] = a["followers_count"]
    with open(JS + ".tmp", "w", encoding="utf-8") as fo: json.dump(dict(updated=day, followers=hist, posts=posts), fo, ensure_ascii=False, indent=1)
    os.replace(JS + ".tmp", JS)
    if not table: print("METRICS_SAVED", len(posts), "posts, followers", a["followers_count"]); return
    with open(os.path.join(ROOT, "reports", "insights.md"), "a", encoding="utf-8") as fo: fo.write(text + "\n")


if __name__ == "__main__":
    d = [x for x in sys.argv[1:] if x.isdigit()]
    try: main(int(d[0]) if d else 7, "--print" not in sys.argv, "--json" not in sys.argv)
    except ApiError as e: raise SystemExit("ERROR " + redact(e))
