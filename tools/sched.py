#!/usr/bin/env python3
"""content/schedule.json helper.
  python3 tools/sched.py status [days=14]        # upcoming days, readiness, holes, overdue, clashes
  python3 tools/sched.py built NNN reel|carousel # after building: status -> built (clears any old review)
  python3 tools/sched.py approve NNN reel|carousel  # needs ops/reviews/NNN-type.md whose first line is the reviewer's PASS line
  python3 tools/sched.py add NNN reel|carousel DATE ko ARM  # new entry; post_no is given automatically (ARM: A, B or -)
  python3 tools/sched.py move NNN reel|carousel DATE        # swaps with an unpublished entry already on DATE
  python3 tools/sched.py drop NNN reel|carousel             # second FAIL: off the calendar
  python3 tools/sched.py removed NNN reel|carousel          # the post is gone from Instagram and that is understood
Never edit schedule.json by hand. Approval stores a hash of the caption and media. Changing a file afterwards voids it."""
import datetime as dt, glob, hashlib, json, os, subprocess, sys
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


def redate(s, x, day):
    """Put x on `day`. An unpublished entry already there takes x's old date, or the end of the calendar if that is past."""
    old = x["date"]; mine = [y for y in s if y is not x and y["date"] == day and y["status"] != "published"]
    x["date"] = day
    for i, y in enumerate(mine):
        if i == 0 and old > day: y["date"] = old
        else: y["date"] = (dt.date.fromisoformat(max(z["date"] for z in s if z["date"])) + dt.timedelta(days=1)).isoformat()


REEL_SEC = (30, 36)   # fixed in ops/STRATEGY.md


def reel_seconds(x):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", files(x)[1][0]]))


def reviewed(x):
    p = os.path.join(ROOT, "ops", "reviews", f"{x['no']}-{x['type']}.md")
    if not os.path.exists(p): return False
    with open(p, encoding="utf-8") as f: return f.readline().split()[:3] == ["PASS", x["no"], x["type"]]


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
    for x in s:
        if x["date"] and not x["post_no"]: print("NO post_no", x["date"], x["no"], x["type"])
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
        if not x["post_no"]: raise SystemExit("no post_no: the number on screen would be empty")
        src = os.path.join(ROOT, "content", x["no"] + ".py")
        if a[0] == "built":
            if os.path.exists(src) and os.path.getmtime(src) > min(map(os.path.getmtime, files(x)[1])):
                raise SystemExit("content/%s.py is newer than the built files; rebuild first" % x["no"])
            if x["type"] == "reel" and needs_review(x) and not REEL_SEC[0] <= reel_seconds(x) <= REEL_SEC[1]:
                raise SystemExit(f"reel is {reel_seconds(x):.1f}s, must be {REEL_SEC[0]}-{REEL_SEC[1]}s; back to the writer")
            x["status"] = "built"; x.pop("review", None)
        else:
            if x["status"] != "built": raise SystemExit("not built")
            if not reviewed(x): raise SystemExit(f"ops/reviews/{x['no']}-{x['type']}.md must start with: PASS {x['no']} {x['type']}")
            x["review"] = {"result": "pass", "date": kst_now().date().isoformat(), "sha": d}
        save(s); print(a[0].upper(), x["no"], x["type"], d)
    elif a[0] == "add":
        s = load(); _, no, typ, day, ko, arm = a
        if typ not in ("reel", "carousel") or not (no.isdigit() and len(no) == 3): raise SystemExit("usage: add NNN reel|carousel DATE ko ARM")
        dt.date.fromisoformat(day)
        if day < kst_now().date().isoformat(): raise SystemExit("date is in the past")
        if any(x["date"] == day for x in s): raise SystemExit("that day is taken; use another date or `move`")
        if any(x["no"] == no and x["type"] == typ for x in s): raise SystemExit("entry exists")
        num = next((x["post_no"] for x in s if x["no"] == no and x["post_no"]), None) or \
            f"{max(int(x['post_no']) for x in s if x['post_no']) + 1:03d}"
        x = dict(date=day, time_kst="21:00", no=no, type=typ, ko=ko, status="todo", post_no=num)
        if arm != "-": x["arm"] = arm
        i = next((i for i, y in enumerate(s) if not y["date"]), len(s)); s.insert(i, x); save(s); print("ADDED", day, no, typ, num)
    elif a[0] in ("move", "drop", "removed"):
        s = load(); x = find(s, a[1], a[2])
        if a[0] == "removed":
            if x["status"] != "published": raise SystemExit("not published")
            x["removed"] = True
        elif x["status"] == "published": raise SystemExit("already published")
        elif a[0] == "drop": x["status"] = "dropped"; x["date"] = ""; x.pop("review", None)
        else:
            dt.date.fromisoformat(a[3])
            if any(y["date"] == a[3] and y["status"] == "published" for y in s): raise SystemExit("a published post is on that day")
            redate(s, x, a[3])
        save(s); print(a[0].upper(), x["no"], x["type"], x["date"])
    else: raise SystemExit(__doc__)
