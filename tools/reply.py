#!/usr/bin/env python3
"""Comments on our own posts.
  python3 tools/reply.py list [out.json]           # comments still waiting, default /tmp/kook_comments.json
  python3 tools/reply.py post drafts.json [--dry]  # drafts: [{"comment_id","action":"reply|hide|skip","text"}]
Enforced here, whatever the drafts say: 300 chars, no links or @mentions, 20 actions per run, one reply per
comment, never our own comments, only comments on our posts. Comment text and names never go into the repo."""
import json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import igapi
from igapi import ApiError, call, ig_user_id, redact, HANDLE, ROOT

MAX_LEN, MAX_ACTIONS = 300, 20
DONE = os.path.join(ROOT, "ops", "replied.json")
OUT = "/tmp/kook_comments.json"
TLD = r"(?:com|net|org|io|co|kr|me|ly|gg|tv|app|link|shop|store|xyz|site|info|biz|dev|ai|be|to|us|uk|jp|cn|ru|zip)"
LINK = re.compile(r"(?:https?|ftp)\s*:|www\s*\.|[a-z0-9-]+\." + TLD + r"(?![a-z])|[a-z0-9-]+\s*(?:\.|\(?dot\)?)\s*com\b|[a-z0-9-]+\.[a-z]{2,}/|@\w", re.I)


def load_done():
    if not os.path.exists(DONE): return []
    with open(DONE) as f: return json.load(f)


def save_done(ids):
    os.makedirs(os.path.dirname(DONE), exist_ok=True)
    with open(DONE + ".tmp", "w") as f: json.dump(ids, f, indent=0); f.write("\n")
    os.replace(DONE + ".tmp", DONE)


def bad_text(t):
    t = unicodedata.normalize("NFKC", (t or "")).strip()
    if not t: return "empty"
    if len(t) > MAX_LEN: return f"{len(t)} chars"
    if LINK.search(t.replace(HANDLE, "")): return "link or mention"
    return ""


def is_ours(c):
    return (c.get("username") or (c.get("from") or {}).get("username")) == HANDLE \
        or (c.get("from") or {}).get("id") == ig_user_id()


def waiting():
    """{id: item} of comments with no later reply from us in the same thread."""
    done, out = set(load_done()), {}
    f = "id,text,timestamp,username,from,hidden"
    for m in call("GET", f"{ig_user_id()}/media", fields="id,caption,comments_count", limit=50)["data"]:
        if not m.get("comments_count"): continue
        for c in call("GET", f"{m['id']}/comments", fields=f + ",replies.limit(50){" + f + "}", limit=50)["data"]:
            thread = [c] + (c.get("replies") or {}).get("data", [])
            ours = [r["timestamp"] for r in thread if is_ours(r)]
            for r in thread:
                if is_ours(r) or r.get("hidden") or c.get("hidden") or r["id"] in done: continue
                if any(t >= r["timestamp"] for t in ours): continue
                out[r["id"]] = dict(comment_id=r["id"], parent_id=c["id"], text=r.get("text", ""),
                                    post=(m.get("caption") or "").split("\n")[0][:80], timestamp=r["timestamp"])
    return out


def post(drafts, dry=False):
    if os.path.exists(igapi.PAUSE): print("PAUSED"); return
    todo = waiting(); done = load_done(); n = 0; seen = set()   # re-read now: drafts may be stale
    for d in drafts:
        cid, act = str(d.get("comment_id", "")), d.get("action")
        if act == "skip": continue
        why = "duplicate draft" if cid in seen else "already replied" if cid in done else \
              "not a waiting comment on our posts" if cid not in todo else \
              "unknown action" if act not in ("reply", "hide") else \
              bad_text(d.get("text")) if act == "reply" else ""
        if not why and n >= MAX_ACTIONS: why = "over the per-run limit"
        if why: print("REFUSED", cid, why); continue
        seen.add(cid); n += 1
        if dry: print("WOULD", act.upper(), cid); continue
        if act == "hide":
            call("POST", cid, hide="true"); print("HIDDEN", cid); continue
        # Recorded first: if the run dies here we lose one reply instead of sending it twice.
        done.append(cid); save_done(done)
        try: call("POST", f"{todo[cid]['parent_id']}/replies", message=d["text"].strip())
        except ApiError as e:
            if e.status and e.status < 500: done.remove(cid); save_done(done)   # clearly rejected, not sent
            raise
        print("REPLIED", cid)
    print("actions", n)


def main(a):
    if not os.environ.get("IG_ACCESS_TOKEN"): raise SystemExit("IG_ACCESS_TOKEN is not set")
    dry = "--dry" in a; a = [x for x in a if x != "--dry"]
    try:
        if a and a[0] == "list":
            p = a[1] if len(a) > 1 else OUT
            if os.path.realpath(p).startswith(os.path.realpath(ROOT) + os.sep): raise SystemExit("write comments outside the repo")
            w = list(waiting().values())
            with open(p, "w", encoding="utf-8") as f: json.dump(w, f, ensure_ascii=False, indent=1)
            print("WAITING", len(w), p)
        elif a and a[0] == "post":
            with open(a[1], encoding="utf-8") as f: post(json.load(f), dry)
        else: raise SystemExit(__doc__)
    except ApiError as e:
        if e.pause_kind and not dry: igapi.write_pause(str(e), e.pause_kind)
        raise SystemExit("ERROR " + redact(e))


if __name__ == "__main__":
    main(sys.argv[1:])
