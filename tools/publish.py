#!/usr/bin/env python3
"""kook_kook.zip Instagram publisher.
  python3 tools/publish.py check                     # token + account check, no posting
  python3 tools/publish.py today                     # publish today's entry (KST); safe to run again
  python3 tools/publish.py today --dry [--date YYYY-MM-DD]  # whole flow, read-only
  python3 tools/publish.py sync                      # mark entries that are already live as published
  python3 tools/publish.py verify [--dry]            # are the last 3 published posts still on Instagram?
  python3 tools/publish.py reel|post NNN --check     # create the container only, never publish
  python3 tools/publish.py reel|post NNN [--dry]     # one entry, with the same guards as `today`
Result words: PUBLISHED / ALREADY / TOO_SOON / NOTHING_READY / PAUSED / WOULD_PUBLISH. Notes that can come before them:
ON_INSTAGRAM / NOT_READY / PULLED_FORWARD. NOT_BUILT, ERROR, GONE and PAUSE_WRITTEN exit 1.
Every real `today` leaves one line in ops/runlog.jsonl; the same error two days running writes ops/PAUSE.
State is saved right after each publish. Instagram itself is the source of truth for "already posted"."""
import datetime as dt, json, os, sys, time, unicodedata, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import igapi, sched
from igapi import ApiError, call, ig_user_id, redact, BRANCH, REPO, ROOT

GAP_HOURS = 12
PULL_FROM = "2027-01-01"   # entries before this belong to the old schedule and are never swapped
IG_TYPE = {"reel": "REELS", "carousel": "FEED"}


LAST = [""]   # result word of this run, for the run log


def say(word, *rest): LAST[0] = word; print(word, *rest)


def first_line(t):
    for l in (t or "").splitlines():
        if l.strip(): return " ".join(unicodedata.normalize("NFC", l).split())
    return ""


def kst_day(t): return (t + dt.timedelta(hours=9)).date().isoformat()


def ts(m): return dt.datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z")


def recent(limit=50):
    r = call("GET", f"{ig_user_id()}/media", fields="id,media_product_type,timestamp,caption,permalink", limit=limit)
    if "data" not in r: raise ApiError(f"unexpected media list: {list(r)}")
    return r["data"]


def caption_of(x):
    p = sched.files(x)[0]
    if not os.path.exists(p): return ""
    with open(p, encoding="utf-8") as f: return f.read().strip()


def live_copy(x, media):
    want = first_line(caption_of(x))
    if not want: return None
    return next((m for m in media if m.get("media_product_type") == IG_TYPE[x["type"]]
                 and first_line(m.get("caption")) == want), None)


def mark(s, x, m):
    """Record the post and, in the same save, put it on the day it really went out."""
    x["status"] = "published"; x["media_id"] = m["id"]
    if m.get("permalink"): x["permalink"] = m["permalink"]
    if m.get("timestamp"):
        x["published_at"] = m["timestamp"]; day = kst_day(ts(m))
        if day >= PULL_FROM and x["date"] != day: sched.redate(s, x, day)
    for k in ("permalink", "published_at"):   # same key order from `today` and `sync`, so two runs write the same file
        if k in x: x[k] = x.pop(k)
    sched.save(s)


def posted_on(x): return kst_day(ts({"timestamp": x["published_at"]})) if x.get("published_at") else x["date"]


def sync(s, media, dry=False):
    """Entries already live on Instagram become published (also fills missing ids/links)."""
    n = 0
    for x in s:
        if not x["date"] or x.get("media_id"): continue
        m = live_copy(x, media)
        if m:
            n += 1; print("ON_INSTAGRAM", x["no"], x["type"], m.get("permalink", ""))
            if not dry: mark(s, x, m)
    return n


def urls(x):
    d = "reels" if x["type"] == "reel" else "posts"
    return [(f"https://raw.githubusercontent.com/{REPO}/{BRANCH}/{d}/{x['no']}/{os.path.basename(p)}", p)
            for p in sched.files(x)[1]]


def preflight(x):
    """The public URL must serve exactly the reviewed file (not pushed / stale cache otherwise)."""
    for u, p in urls(x):
        try:
            with igapi._open(urllib.request.Request(u, method="HEAD")) as r: size = int(r.headers.get("Content-Length") or -1)
        except OSError as e: raise ApiError(f"media URL not reachable {u}: {e}") from None
        if size != os.path.getsize(p): raise ApiError(f"media URL differs from local file: {u}")
    n = len(urls(x))
    if x["type"] == "carousel" and not 2 <= n <= 10: raise ApiError(f"carousel has {n} images")


def wait_ready(cid, tries=72):
    for _ in range(tries):
        s = call("GET", cid, fields="status_code,status")
        if s.get("status_code") == "FINISHED": return
        if s.get("status_code") in ("ERROR", "EXPIRED"): raise ApiError(f"container {cid} failed: {s}")
        time.sleep(5)
    raise ApiError(f"container {cid} not ready")


def container(x):
    uid = ig_user_id(); cap = caption_of(x)
    if x["type"] == "reel":
        c = call("POST", f"{uid}/media", media_type="REELS", video_url=urls(x)[0][0], caption=cap,
                 share_to_feed="true", thumb_offset="1000", audio_name="kook kook lofi",
                 is_ai_generated="true")   # the narration voice is synthetic
    else:
        kids = [call("POST", f"{uid}/media", image_url=u, is_carousel_item="true")["id"] for u, _ in urls(x)]
        for k in kids: wait_ready(k)
        c = call("POST", f"{uid}/media", media_type="CAROUSEL", children=",".join(kids), caption=cap)
    wait_ready(c["id"]); return c["id"]


def blocked_by_recent(media, now):
    """At most one post per KST day and none within GAP_HOURS of the last one."""
    if not media: return ""
    last = max(map(ts, media)); kst = dt.timedelta(hours=9)
    if now - last < dt.timedelta(hours=GAP_HOURS): return f"last post {(now - last).total_seconds() / 3600:.1f}h ago"
    if (last + kst).date() >= (now + kst).date(): return "already posted this KST day"
    return ""


def publish_entry(s, x, now):
    preflight(x)
    cid = container(x)
    # Containers take minutes. Look again in case another run posted meanwhile.
    media = recent(); m = live_copy(x, media)
    if m: mark(s, x, m); say("ALREADY", x["no"], x["type"], m.get("permalink", "")); return
    why = blocked_by_recent(media, now)
    if why: say("TOO_SOON", why); return
    try:
        pid = call("POST", f"{ig_user_id()}/media_publish", creation_id=cid)["id"]
    except (ApiError, KeyError) as e:   # it may still have gone out: ask Instagram, never re-send
        for _ in range(4):
            time.sleep(15)
            m = live_copy(x, recent())
            if m: mark(s, x, m); say("PUBLISHED", m.get("permalink", ""), "(confirmed after error)"); return
        raise ApiError(f"publish failed and the post is not on Instagram: {e}", getattr(e, "code", None)) from None
    mark(s, x, {"id": pid, "timestamp": now.strftime("%Y-%m-%dT%H:%M:%S+0000")})   # saved before anything else can fail
    try: mark(s, x, {"id": pid, **call("GET", pid, fields="permalink,timestamp")})
    except ApiError as e: print("note: permalink lookup failed:", e)
    say("PUBLISHED", x["no"], x["type"], x.get("permalink", pid))


def choose(s, today):
    """Today's entry if ready, else the next ready one. Returns (entry, pulled forward?)."""
    mine = [x for x in s if x["date"] == today and x["status"] != "published"]
    for x in mine:
        why = sched.not_ready(x)
        if not why: return x, False
        print("NOT_READY", x["no"], x["type"], why)
    if today < PULL_FROM: return None, False
    c = sorted((x for x in s if x["date"] >= PULL_FROM and x["date"] != today and not sched.not_ready(x)),
               key=lambda x: x["date"])
    return (c[0], True) if c else (None, False)


def today(dry=False, date=None):
    if os.path.exists(igapi.PAUSE): say("PAUSED", open(igapi.PAUSE, encoding="utf-8").read().strip()); return
    now = dt.datetime.now(dt.timezone.utc)
    if date:
        if not dry: raise SystemExit("--date is only allowed with --dry")
        now = dt.datetime.fromisoformat(date + "T21:07:00+09:00").astimezone(dt.timezone.utc)
    day = kst_day(now)
    s = sched.load(); media = recent(); sync(s, media, dry)
    done = [x for x in s if x["status"] == "published" and posted_on(x) == day]
    if done: say("ALREADY", *[f"{x['no']} {x['type']} {x.get('permalink', '')}" for x in done]); return
    why = blocked_by_recent(media, now)
    if why: say("TOO_SOON", why); return
    x, move = choose(s, day)
    if not x:
        # still an error when something was planned, so nobody mistakes it for a quiet day
        if any(e["date"] == day for e in s): raise SystemExit(f"NOT_BUILT {day}: nothing ready to publish")
        say("NOTHING_READY", day); return
    if dry:
        preflight(x)
        print("WOULD_PUBLISH", day, x["no"], x["type"], x["post_no"], x["ko"], "(pulled forward from %s)" % x["date"] if move else "")
        print(first_line(caption_of(x))); print("\n".join(u for u, _ in urls(x))); return
    if move:
        print("PULLED_FORWARD", x["no"], x["type"], "from", x["date"])
    publish_entry(s, x, now)


def verify(dry=False):
    """Instagram removing a post, or limiting the account, does not show up in `check`."""
    s = [x for x in sched.load() if x["status"] == "published" and x.get("media_id") and not x.get("removed")]
    last = sorted(s, key=lambda x: x.get("published_at") or x["date"])[-3:]; live = {m["id"] for m in recent()}
    gone = [x for x in last if x["media_id"] not in live]
    if not gone: print("VERIFIED", len(last)); return
    names = ", ".join(f"{x['no']} {x['type']}" for x in gone); print("GONE", names)
    if not dry: igapi.write_pause(f"published post no longer on Instagram: {names}", "ACCOUNT")
    raise SystemExit(1)


RUNLOG = os.path.join(ROOT, "ops", "runlog.jsonl")


def log_run(out, err=None):
    """One line per real run. Same error twice today and once yesterday, with nothing posted -> PAUSE."""
    now = dt.datetime.now(dt.timezone.utc); day = kst_day(now)
    key = "" if not err else f"code {err.code}" if err.code else redact(err)[:60]
    os.makedirs(os.path.dirname(RUNLOG), exist_ok=True)
    with open(RUNLOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(dict(t=now.strftime("%Y-%m-%dT%H:%M:%SZ"), day=day, out=out, error=key), ensure_ascii=False) + "\n")
    if not err or os.path.exists(igapi.PAUSE): return
    with open(RUNLOG, encoding="utf-8") as f: rows = [json.loads(l) for l in f if l.strip()]
    yday = kst_day(now - dt.timedelta(days=1)); two = [r for r in rows if r["day"] in (day, yday)]
    same = [r["day"] for r in two if r["error"] == key]
    if same.count(day) >= 2 and yday in same and not any(r["out"] in ("PUBLISHED", "ALREADY") for r in two):
        igapi.write_pause(f"same publishing error two days in a row: {key}", "REPEAT_FAIL")


def one(no, typ, dry, check):
    s = sched.load(); x = sched.find(s, no, typ)
    if check:
        preflight(x); print("container ready", container(x), "(not published)"); return
    if os.path.exists(igapi.PAUSE): print("PAUSED"); return
    now = dt.datetime.now(dt.timezone.utc); media = recent(); m = live_copy(x, media)
    if m:
        if not dry: mark(s, x, m)
        print("ALREADY", m.get("permalink", "")); return
    why = blocked_by_recent(media, now) or sched.not_ready(x)
    if why: raise SystemExit(f"REFUSED {why}")
    if dry: preflight(x); print("WOULD_PUBLISH", no, typ)
    else: publish_entry(s, x, now)


def main(a):
    if not os.environ.get("IG_ACCESS_TOKEN"): raise SystemExit("IG_ACCESS_TOKEN is not set")
    cmd, dry = (a[0] if a else "check"), "--dry" in a
    try:
        if cmd == "check":
            u = call("GET", ig_user_id(), fields="id,username,media_count,followers_count")
            if u.get("username") != igapi.HANDLE: raise SystemExit("wrong account")
            print("OK", u, call("GET", f"{ig_user_id()}/content_publishing_limit", fields="quota_usage")["data"])
        elif cmd == "today":
            LAST[0] = ""
            try: today(dry, a[a.index("--date") + 1] if "--date" in a else None)
            except SystemExit:
                if not dry: log_run("NOT_BUILT")
                raise
            if not dry: log_run(LAST[0])
        elif cmd == "verify": verify(dry)
        elif cmd == "sync": print("synced", sync(sched.load(), recent(), dry))
        elif cmd in ("reel", "post"): one(a[1], "reel" if cmd == "reel" else "carousel", dry, "--check" in a)
        else: raise SystemExit(__doc__)
    except ApiError as e:
        if e.pause_kind and not dry and cmd != "check": igapi.write_pause(str(e), e.pause_kind)
        if cmd == "today" and not dry: log_run("ERROR", e)
        raise SystemExit("ERROR " + redact(e))


if __name__ == "__main__":
    main(sys.argv[1:])
