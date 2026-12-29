#!/usr/bin/env python3
"""content/schedule.json helper.
  python3 tools/sched.py status [days=14]        # upcoming days, readiness, holes, overdue, clashes
  python3 tools/sched.py built NNN reel|carousel # after building: status -> built (clears any old review)
  python3 tools/sched.py approve NNN reel|carousel  # ONLY after the reviewer agent said PASS
Approval stores a hash of the caption and media. Changing a file afterwards voids it."""
import datetime as dt, glob, hashlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from igapi import ROOT

PATH = os.path.join(ROOT, "content", "schedule.json")


def load():
    with open(PATH, encoding="utf-8") as f: return json.load(f)


def save(s):
    tmp = PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=1); f.write("\n")
    os.replace(tmp, PATH)


def files(x):
    if x["type"] == "reel":
        d = os.path.join(ROOT, "reels", x["no"]); media = [os.path.join(d, "reel.mp4")]
    else:
        d = os.path.join(ROOT, "posts", x["no"]); media = sorted(glob.glob(os.path.join(d, "slide-*.jpg")))
    return os.path.join(d, "caption.txt"), media


def digest(x):
    cap, media = files(x)
    if not os.path.exists(cap) or not media or not all(map(os.path.exists, media)): return None
    h = hashlib.sha256()
    for p in [cap] + media:
        with open(p, "rb") as f: h.update(os.path.basename(p).encode() + f.read())
    return h.hexdigest()[:16]


def needs_review(x):
    return x["no"].isdigit() and int(x["no"]) >= 101 or x.get("date", "") >= "2027-01-01"


def not_ready(x):
    """'' when publishable, else the reason."""
    if x["status"] != "built": return f"status={x['status']}"
    d = digest(x)
    if not d: return "files missing"
    if needs_review(x):
        r = x.get("review") or {}
        if r.get("result") != "pass": return "not reviewed"
        if r.get("sha") != d: return "changed after review"
    return ""


def find(s, no, typ):
    m = [x for x in s if x["no"] == no and x["type"] == typ and x["status"] != "published"] or \
        [x for x in s if x["no"] == no and x["type"] == typ]
    if not m: raise SystemExit(f"no schedule entry {no} {typ}")
    return m[0]


def kst_now():
    return dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=9)


def status(days=14):
    s = load(); t = kst_now().date(); by = {}
    for x in s:
        if x["date"]: by.setdefault(x["date"], []).append(x)
    for i in range(days):
        d = (t + dt.timedelta(days=i)).isoformat()
        for x in by.get(d, []) or [None]:
            if not x: print(d, "-- HOLE --"); continue
            r = "PUBLISHED" if x["status"] == "published" else (not_ready(x) or "READY")
            print(d, x["no"], x["type"], x["post_no"], x["ko"], "|", r)
        if len(by.get(d, [])) > 1: print(d, "CLASH: more than one entry")
    for x in s:
        if x["date"] and x["date"] < t.isoformat() and x["status"] != "published":
            print("OVERDUE", x["date"], x["no"], x["type"], x["ko"], "->", not_ready(x) or "READY")
    nos = {}
    for x in s:
        if x["post_no"]: nos.setdefault(x["post_no"], set()).add(x["no"])
    for k, v in nos.items():
        if len(v) > 1: print("DUPLICATE post_no", k, sorted(v))


if __name__ == "__main__":
    a = sys.argv[1:] or ["status"]
    if a[0] == "status": status(int(a[1]) if len(a) > 1 else 14)
    elif a[0] in ("built", "approve"):
        s = load(); x = find(s, a[1], a[2]); d = digest(x)
        if x["status"] == "published": raise SystemExit("already published")
        if not d: raise SystemExit("files missing; build first")
        src = os.path.join(ROOT, "content", x["no"] + ".py")
        if a[0] == "built" and os.path.exists(src) and os.path.getmtime(src) > min(map(os.path.getmtime, files(x)[1])):
            raise SystemExit("content/%s.py is newer than the built files; rebuild first" % x["no"])
        if a[0] == "built": x["status"] = "built"; x.pop("review", None)
        elif x["status"] != "built": raise SystemExit("not built")
        else: x["review"] = {"result": "pass", "date": kst_now().date().isoformat(), "sha": d}
        save(s); print(a[0].upper(), x["no"], x["type"], d)
    else: raise SystemExit(__doc__)
