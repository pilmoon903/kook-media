#!/usr/bin/env python3
"""kook_kook.zip Instagram publisher (Instagram API with Facebook Login, graph.facebook.com).

usage:
  python3 tools/publish.py check           # token + IG account check, no posting
  python3 tools/publish.py post 003         # publish posts/003 as a carousel
  python3 tools/publish.py post 003 --dry   # build URLs/caption only
  python3 tools/publish.py reel 002         # publish reels/002/reel.mp4 as a Reel
  python3 tools/publish.py today [--dry]     # publish what content/schedule.json lists for today (KST)
  python3 tools/publish.py reel 002 --check # create container only, wait until FINISHED, do not publish
env: IG_ACCESS_TOKEN (required), IG_USER_ID (optional, auto-discovered), MEDIA_BRANCH (default: media)
"""
import json, os, sys, time, urllib.parse, urllib.request, urllib.error

API = "https://graph.facebook.com/v23.0"
REPO = "pilmoon903/kook-media"
BRANCH = os.environ.get("MEDIA_BRANCH", "media")
HANDLE = "kook_kook.zip"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def call(method, path, **params):
    params["access_token"] = os.environ["IG_ACCESS_TOKEN"]
    data = urllib.parse.urlencode(params).encode()
    url = f"{API}/{path}"
    if method == "GET":
        req = urllib.request.Request(url + "?" + data.decode())
    else:
        req = urllib.request.Request(url, data=data, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        raise SystemExit(f"API error {e.code} on {method} {path}: {body}")


def ig_user_id():
    return os.environ.get("IG_USER_ID", "17841423400224093")  # kook_kook.zip
    # 1) pages the token can see
    try:
        pages = call("GET", "me/accounts", fields="name,instagram_business_account{id,username}")
        for p in pages.get("data", []):
            ig = p.get("instagram_business_account")
            if ig and ig.get("username") == HANDLE:
                return ig["id"]
    except SystemExit as e:
        print("me/accounts:", e)
    # 2) business-owned IG accounts
    for biz in ("1029599116216089",):
        for edge in ("owned_instagram_accounts", "instagram_accounts"):
            try:
                r = call("GET", f"{biz}/{edge}", fields="id,username")
                for a in r.get("data", []):
                    if a.get("username") == HANDLE:
                        return a["id"]
                    print(f"{edge}:", a)
            except SystemExit as e:
                print(f"{biz}/{edge}:", e)
    raise SystemExit("IG user id not found; set IG_USER_ID")


def wait_ready(cid, tries=60):
    for _ in range(tries):
        s = call("GET", cid, fields="status_code,status")
        if s.get("status_code") == "FINISHED":
            return
        if s.get("status_code") in ("ERROR", "EXPIRED"):
            raise SystemExit(f"container {cid} failed: {s}")
        time.sleep(5)
    raise SystemExit(f"container {cid} not ready")


def post(no, dry=False):
    d = os.path.join(ROOT, "posts", no)
    imgs = sorted(f for f in os.listdir(d) if f.endswith(".jpg"))
    caption = open(os.path.join(d, "caption.txt"), encoding="utf-8").read().strip()
    urls = [f"https://raw.githubusercontent.com/{REPO}/{BRANCH}/posts/{no}/{f}" for f in imgs]
    print(len(urls), "images;", len(caption), "caption chars")
    if dry:
        print("\n".join(urls)); return
    uid = ig_user_id()
    kids = []
    for u in urls:
        c = call("POST", f"{uid}/media", image_url=u, is_carousel_item="true")
        kids.append(c["id"])
    for k in kids:
        wait_ready(k)
    car = call("POST", f"{uid}/media", media_type="CAROUSEL", children=",".join(kids), caption=caption)
    wait_ready(car["id"])
    pub = call("POST", f"{uid}/media_publish", creation_id=car["id"])
    info = call("GET", pub["id"], fields="permalink,timestamp")
    print("PUBLISHED", json.dumps(info))


def today(dry=False):
    """Publish whatever content/schedule.json lists for today's KST date (status must be 'built')."""
    import datetime as dt
    sched_p = os.path.join(ROOT, "content", "schedule.json")
    sched = json.load(open(sched_p, encoding="utf-8"))
    kst = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=9)).date().isoformat()
    items = [x for x in sched if x["date"] == kst]
    if not items:
        print("NOTHING_TODAY", kst); return
    for x in items:
        if x["status"] == "published":
            print("ALREADY", x); continue
        if x["status"] != "built":
            raise SystemExit(f"NOT_BUILT {x}")
        if dry:
            print("WOULD_PUBLISH", x); continue
        reel(x["no"]) if x["type"] == "reel" else post(x["no"])
        x["status"] = "published"
    json.dump(sched, open(sched_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def reel(no, check_only=False):
    d = os.path.join(ROOT, "reels", no)
    caption = open(os.path.join(d, "caption.txt"), encoding="utf-8").read().strip()
    url = f"https://raw.githubusercontent.com/{REPO}/{BRANCH}/reels/{no}/reel.mp4"
    uid = ig_user_id()
    c = call("POST", f"{uid}/media", media_type="REELS", video_url=url, caption=caption,
             share_to_feed="true", thumb_offset="1000", audio_name="kook kook lofi")
    wait_ready(c["id"])
    print("container ready", c["id"])
    if check_only:
        return
    pub = call("POST", f"{uid}/media_publish", creation_id=c["id"])
    info = call("GET", pub["id"], fields="permalink,timestamp")
    print("PUBLISHED", json.dumps(info))


if __name__ == "__main__":
    if not os.environ.get("IG_ACCESS_TOKEN"):
        raise SystemExit("IG_ACCESS_TOKEN is not set")
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "check":
        print("me:", call("GET", "me", fields="id,name"))
        uid = ig_user_id()
        print("ig:", call("GET", uid, fields="id,username,media_count"))
        print("limit:", call("GET", f"{uid}/content_publishing_limit", fields="quota_usage,config"))
    elif cmd == "post":
        post(sys.argv[2], dry="--dry" in sys.argv)
    elif cmd == "today":
        today(dry="--dry" in sys.argv)
    elif cmd == "reel":
        reel(sys.argv[2], check_only="--check" in sys.argv)
