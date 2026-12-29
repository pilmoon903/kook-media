"""Fake-API tests: python3 tests/test_tools.py   (never touches Instagram)"""
import contextlib, datetime as dt, io, json, os, shutil, sys, tempfile, unittest, urllib.error, urllib.parse
from unittest import mock
TOKEN = "EAAfakeTOKENfakeTOKENfakeTOKEN123456"
os.environ["IG_ACCESS_TOKEN"] = TOKEN
TMP = tempfile.mkdtemp(); os.environ["KOOK_ROOT"] = TMP
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import igapi, sched, publish, reply, insights, watchdog

UTC = dt.timezone.utc
NOW = dt.datetime(2027, 1, 5, 12, 7, tzinfo=UTC)   # 21:07 KST
DAY = "2027-01-05"


class Clock(dt.datetime):
    now_ = NOW
    @classmethod
    def now(cls, tz=None): return cls.now_


class Resp(io.BytesIO):
    headers = {}


class IG:
    """Tiny fake Instagram."""
    def __init__(self): self.media, self.posts, self.fail, self.cont, self.comments, self.sent = [], [], {}, {}, {}, []
    def add(self, cap, typ, when):
        m = dict(id=f"m{len(self.media)}", media_product_type=typ, caption=cap, permalink="https://ig/x",
                 timestamp=when.strftime("%Y-%m-%dT%H:%M:%S+0000")); self.media.insert(0, m); return m
    def __call__(self, req, timeout=60):
        u = urllib.parse.urlparse(req.full_url)
        if u.netloc.startswith("raw."):
            p = os.path.join(TMP, *u.path.split("/")[4:]); r = Resp()
            if not os.path.exists(p): raise urllib.error.HTTPError(req.full_url, 404, "nf", {}, io.BytesIO())
            r.headers = {"Content-Length": str(os.path.getsize(p))}; return r
        q = dict(urllib.parse.parse_qsl(u.query or (req.data or b"").decode())); path = u.path.split("/", 2)[2]
        self.posts.append((req.get_method(), path, q)); m = req.get_method()
        f = self.fail.get(path.split("/")[-1])
        if f == "timeout_before": raise urllib.error.URLError("timed out")
        if isinstance(f, tuple):
            raise urllib.error.HTTPError(req.full_url, f[0], "x", {}, io.BytesIO(f[1].encode()))
        o = self.route(m, path, q)
        if f == "timeout_after": raise urllib.error.URLError("timed out")
        return Resp(json.dumps(o).encode())
    def route(self, m, path, q):
        end = path.split("/")[-1]
        if m == "GET" and end == "media":
            return dict(data=[{**x, "comments_count": len(self.comments.get(x["id"], []))} for x in self.media],
                        paging=dict(next=f"https://graph/x?access_token={TOKEN}"))
        if end == "comments": return dict(data=self.comments.get(path.split("/")[0], []))
        if end == "replies": self.sent.append((path.split("/")[0], q["message"])); return dict(id="r1")
        if m == "POST" and end == "media":
            i = f"c{len(self.cont)}"; self.cont[i] = q; return dict(id=i)
        if end == "media_publish":
            c = self.cont[q["creation_id"]]; return dict(id=self.add(c["caption"], "REELS" if c["media_type"] == "REELS" else "FEED", Clock.now_)["id"])
        if m == "POST" and q.get("hide"): self.sent.append((path, "HIDE")); return dict(success=True)
        if path in self.cont: return dict(status_code="FINISHED")
        return next(x for x in self.media if x["id"] == path)
    def n_publish(self): return sum(p.endswith("media_publish") for _, p, _ in self.posts)


def entry(no, typ, date, ready=True):
    x = dict(date=date, no=no, type=typ, ko="k" + no, post_no=no, status="todo")
    d = os.path.join(TMP, "reels" if typ == "reel" else "posts", no); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "caption.txt"), "w").write(f"What is {no} {typ}?\nbody")
    for f in ["reel.mp4"] if typ == "reel" else ["slide-01.jpg", "slide-02.jpg"]: open(os.path.join(d, f), "w").write(no + f)
    if ready: x["status"] = "built"; x["review"] = dict(result="pass", sha=sched.digest(x))
    return x


class T(unittest.TestCase):
    def setUp(self):
        for d in ("reels", "posts", "content", "ops"): shutil.rmtree(os.path.join(TMP, d), ignore_errors=True)
        os.makedirs(os.path.join(TMP, "content")); self.ig = IG(); Clock.now_ = NOW
        fake = mock.Mock(wraps=dt); fake.datetime = Clock; fake.timezone = dt.timezone
        for t, a, v in ((igapi, "_open", self.ig), (publish.time, "sleep", lambda s: None), (publish, "dt", fake)):
            p = mock.patch.object(t, a, v); p.start(); self.addCleanup(p.stop)
    def run_(self, *a, mod=publish):
        b = io.StringIO(); self.code = 0
        with contextlib.redirect_stdout(b):
            try: mod.main(list(a))
            except SystemExit as e: self.code = 1; print(e)
        self.assertNotIn(TOKEN, b.getvalue()); return b.getvalue()
    def sched(self, *x): sched.save(list(x))
    def st(self, no): return next(x for x in sched.load() if x["no"] == no)

    def test_publish_saves_then_second_run_does_nothing(self):
        self.sched(entry("101", "reel", DAY), entry("102", "carousel", "2027-01-06"))
        self.assertIn("PUBLISHED", self.run_("today")); self.assertEqual(self.st("101")["status"], "published")
        self.assertIn("ALREADY", self.run_("today")); self.assertEqual(self.ig.n_publish(), 1)
        self.assertEqual(self.ig.cont["c0"]["is_ai_generated"], "true")
    def test_lost_state_does_not_repost(self):     # published, but the session died before pushing schedule.json
        e = entry("101", "reel", DAY); self.sched(e, entry("102", "reel", "2027-01-06")); self.run_("today")
        self.sched(e, entry("102", "reel", "2027-01-06"))
        self.assertIn("ALREADY", self.run_("today")); self.assertEqual(self.ig.n_publish(), 1); self.assertEqual(self.st("101")["status"], "published")
    def test_crash_right_after_publish(self):      # permalink lookup dies: state must already be on disk
        self.sched(entry("101", "reel", DAY)); real = igapi._once
        def boom(m, path, p):
            if path.startswith("m") and "/" not in path: raise KeyboardInterrupt
            return real(m, path, p)
        with mock.patch.object(igapi, "_once", boom), self.assertRaises(KeyboardInterrupt): self.run_("today")
        self.assertEqual(self.st("101")["status"], "published"); self.run_("today"); self.assertEqual(self.ig.n_publish(), 1)
    def test_publish_timeout_but_live(self):
        self.sched(entry("101", "reel", DAY)); self.ig.fail["media_publish"] = "timeout_after"
        self.assertIn("confirmed after error", self.run_("today")); self.assertEqual(self.ig.n_publish(), 1); self.assertEqual(self.st("101")["status"], "published")
    def test_publish_timeout_not_live(self):
        self.sched(entry("101", "reel", DAY)); self.ig.fail["media_publish"] = "timeout_before"
        self.assertIn("not on Instagram", self.run_("today")); self.assertEqual(self.code, 1); self.assertEqual(self.ig.n_publish(), 1); self.assertEqual(self.st("101")["status"], "built")
    def test_parallel_run_posts_while_containers_build(self):
        self.sched(entry("101", "reel", DAY)); real = publish.container
        def slow(x): c = real(x); self.ig.add("What is 101 reel?\nbody", "REELS", NOW); return c
        with mock.patch.object(publish, "container", slow): self.assertIn("ALREADY", self.run_("today"))
        self.assertEqual(self.ig.n_publish(), 0)
    def test_same_line_other_format_is_not_a_duplicate(self):
        self.sched(entry("101", "reel", DAY)); self.ig.add("What is 101 reel?", "FEED", NOW - dt.timedelta(days=1))
        self.assertIn("PUBLISHED", self.run_("today"))
    def test_gap_rule(self):
        self.sched(entry("101", "reel", DAY)); self.ig.add("something else", "FEED", NOW - dt.timedelta(hours=11))
        self.assertIn("TOO_SOON", self.run_("today")); self.assertEqual(self.ig.n_publish(), 0)
    def test_unfinished_pulls_next_forward(self):
        self.sched(entry("101", "reel", DAY, False), entry("102", "reel", "2027-01-06", False), entry("103", "carousel", "2027-01-07"))
        self.assertIn("PULLED_FORWARD 103", self.run_("today"))
        self.assertEqual((self.st("103")["date"], self.st("101")["date"], self.st("103")["post_no"]), (DAY, "2027-01-07", "103"))
        self.assertEqual(self.ig.n_publish(), 1)
    def test_unreviewed_or_edited_is_never_published(self):
        a = entry("101", "reel", DAY); a.pop("review"); b = entry("102", "reel", "2027-01-06"); self.sched(a, b)
        open(os.path.join(TMP, "reels/102/caption.txt"), "a").write("edited")
        self.assertIn("NOT_BUILT", self.run_("today")); self.assertEqual((self.code, self.ig.n_publish()), (1, 0))
    def test_old_schedule_does_not_pull(self):
        Clock.now_ = dt.datetime(2026, 12, 30, 12, 7, tzinfo=UTC); a = entry("006", "carousel", "2026-12-30", False)
        self.sched(a, entry("101", "reel", "2027-01-01")); self.assertIn("NOT_BUILT", self.run_("today")); self.assertEqual(self.ig.n_publish(), 0)
    def test_dry_is_read_only(self):
        self.sched(entry("101", "reel", DAY)); b = open(sched.PATH).read()
        self.assertIn("WOULD_PUBLISH", self.run_("today", "--dry")); self.assertEqual(open(sched.PATH).read(), b)
        self.assertTrue(all(m == "GET" for m, *_ in self.ig.posts))
    def at(self, day, h, m): Clock.now_ = dt.datetime.fromisoformat(f"{day}T{h:02d}:{m:02d}:00+09:00").astimezone(UTC)
    def test_pull_forward_lost_state_keeps_next_day(self):   # audit 2026-12-30, finding 3
        self.sched(entry("101", "reel", DAY, False), entry("102", "reel", "2027-01-06"), entry("103", "reel", "2027-01-07"))
        with open(sched.PATH) as f: old = f.read()
        self.assertIn("PULLED_FORWARD 102", self.run_("today"))
        with open(sched.PATH, "w") as f: f.write(old)
        self.at(DAY, 22, 37); self.assertIn("ALREADY", self.run_("today")); self.assertEqual((self.st("102")["date"], self.st("101")["date"]), (DAY, "2027-01-06"))
        self.at("2027-01-06", 21, 7); self.assertIn("PUBLISHED 103", self.run_("today")); self.assertEqual(self.ig.n_publish(), 2)
    def test_pull_forward_killed_after_post_keeps_next_day(self):
        self.sched(entry("101", "reel", DAY, False), entry("102", "reel", "2027-01-06"), entry("103", "reel", "2027-01-07")); real = igapi._once
        def boom(m, path, p):
            if path.startswith("m") and "/" not in path: raise KeyboardInterrupt
            return real(m, path, p)
        with mock.patch.object(igapi, "_once", boom), self.assertRaises(KeyboardInterrupt): self.run_("today")
        self.assertEqual((self.st("102")["date"], self.st("101")["date"]), (DAY, "2027-01-06"))
        self.at("2027-01-06", 21, 7); self.assertIn("PUBLISHED 103", self.run_("today"))
    def test_same_error_two_days_pauses(self):
        self.sched(entry("101", "reel", DAY)); self.ig.fail["media"] = (400, json.dumps(dict(error=dict(code=9007, message="x"))))
        for d, h in ((DAY, 21), (DAY, 22), ("2027-01-06", 21)):
            self.at(d, h, 7); self.run_("today"); self.assertFalse(os.path.exists(igapi.PAUSE))
        self.at("2027-01-06", 22, 37); self.run_("today")
        with open(igapi.PAUSE) as f: self.assertTrue(f.read().startswith("REPEAT_FAIL"))
        with open(publish.RUNLOG) as f: self.assertEqual(len(f.readlines()), 4)
    def test_account_limit_pauses(self):
        self.sched(entry("101", "reel", DAY)); self.ig.fail["media"] = (400, json.dumps(dict(error=dict(code=368, message="x")))); self.run_("today")
        with open(igapi.PAUSE) as f: self.assertTrue(f.read().startswith("ACCOUNT"))
    def test_verify_notices_a_removed_post(self):
        self.sched(entry("101", "reel", DAY)); self.run_("today"); self.assertIn("VERIFIED 1", self.run_("verify"))
        self.ig.media.clear(); self.assertIn("GONE 101 reel", self.run_("verify")); self.assertEqual(self.code, 1); self.assertTrue(os.path.exists(igapi.PAUSE))
    def cli(self, *a):
        import subprocess
        r = subprocess.run([sys.executable, os.path.join(os.path.dirname(sched.__file__), "sched.py"), *a], capture_output=True, text=True, env={**os.environ, "KOOK_ROOT": TMP}); return r.stdout + r.stderr
    def test_schedule_commands(self):
        self.sched(entry("101", "carousel", "2099-01-05"), entry("102", "carousel", "2099-01-06"), dict(date="", no="064", type="reel", ko="h", post_no="", status="hold"))
        self.assertIn("MOVE", self.cli("move", "102", "carousel", "2099-01-05")); self.assertEqual((self.st("102")["date"], self.st("101")["date"]), ("2099-01-05", "2099-01-06"))
        self.assertIn("taken", self.cli("add", "111", "reel", "2099-01-06", "k", "A")); self.assertIn("ADDED 2099-01-07 111 reel 103", self.cli("add", "111", "reel", "2099-01-07", "k", "A"))
        x = sched.load(); x[0].pop("review"); sched.save(x); self.assertIn("must start with", self.cli("approve", "101", "carousel"))
        os.makedirs(os.path.join(TMP, "ops", "reviews"))
        with open(os.path.join(TMP, "ops/reviews/101-carousel.md"), "w") as f: f.write("PASS 101 carousel\n")
        self.assertIn("APPROVE", self.cli("approve", "101", "carousel")); self.assertIn("DROP", self.cli("drop", "101", "carousel")); self.assertEqual(self.st("101")["date"], "")
    def test_one_post_without_insights(self):
        self.ig.add("a", "FEED", NOW - dt.timedelta(hours=80)); self.ig.add("b", "FEED", NOW - dt.timedelta(hours=71, minutes=40)); self.sched(); real = self.ig.route
        def route(m, path, q):
            if path.endswith("insights"):
                if path.startswith("m0"): raise urllib.error.HTTPError("u", 400, "x", {}, io.BytesIO(b'{"error":{"code":100}}'))
                return dict(data=[dict(name="reach", values=[dict(value=5)])])
            return real(m, path, q)
        with mock.patch.object(self.ig, "route", route), contextlib.redirect_stdout(io.StringIO()): p = insights.collect(NOW)
        self.assertEqual(list(p), ["m1"]); self.assertIsNone(p["m1"]["at72h"])
    def test_watchdog_alerts_once(self):
        def pub(d): x = entry("1", "reel", d); x["status"] = "published"; return x
        base = dt.datetime(2027, 1, 5, 14, 10, tzinfo=UTC); s = [pub("2027-01-05")]   # last post and last push on 1/5
        hits = [len(watchdog.problems(s, base - dt.timedelta(minutes=20), base + dt.timedelta(days=i))) for i in range(5)]
        self.assertEqual(hits, [0, 0, 2, 0, 0])
    def test_dry_date_is_a_kst_day(self):
        self.sched(entry("101", "reel", DAY), entry("102", "reel", "2027-01-06")); Clock.now_ = NOW - dt.timedelta(days=5)
        self.assertIn(f"WOULD_PUBLISH {DAY} 101", self.run_("today", "--dry", "--date", DAY)); self.assertEqual(self.ig.n_publish(), 0)
    def test_media_not_pushed(self):
        self.sched(entry("101", "reel", DAY)); real = self.ig.__call__
        with mock.patch.object(igapi, "BRANCH", "x"), mock.patch.object(publish, "BRANCH", "media/nope"): self.assertIn("not reachable", self.run_("today"))
        self.assertEqual(self.ig.n_publish(), 0)
    def test_token_error_redacted_and_pauses(self):
        self.sched(entry("101", "reel", DAY)); self.ig.fail["media"] = (400, json.dumps(dict(error=dict(code=190, message=f"bad access_token={TOKEN} {TOKEN}"))))
        o = self.run_("today"); self.assertIn("***", o); self.assertNotIn(TOKEN, open(igapi.PAUSE).read())
        self.ig.fail = {}; self.assertIn("PAUSED", self.run_("today")); self.assertEqual(self.ig.n_publish(), 0)
    def test_paging_removed(self):
        self.ig.add("a", "FEED", NOW); r = igapi.call("GET", "1/media"); self.assertNotIn("paging", r); self.assertNotIn(TOKEN, json.dumps(r))
        self.assertEqual(igapi.strip_paging(dict(a=[dict(paging=1, b=2)])), dict(a=[dict(b=2)]))

    # --- replies
    def comments(self, n=1):
        m = self.ig.add("cap", "REELS", NOW); t = "2027-01-05T10:00:00+0000"
        self.ig.comments[m["id"]] = [dict(id=f"k{i}", text="hi", username="someone", timestamp=t) for i in range(n)]
        return self.ig.comments[m["id"]]
    def reply_(self, *d, args=()):
        p = os.path.join(tempfile.gettempdir(), "kook_t.json"); json.dump(list(d), open(p, "w")); return self.run_("post", p, *args, mod=reply)
    def test_reply_once(self):
        self.comments(); d = dict(comment_id="k0", action="reply", text="Yes! It means that.")
        self.assertIn("REPLIED", self.reply_(d, d)); self.reply_(d); self.assertEqual(len(self.ig.sent), 1)
        self.assertEqual(json.load(open(reply.DONE)), ["k0"])
    def test_reply_lost_state_uses_instagram(self):
        c = self.comments()[0]; c["replies"] = dict(data=[dict(id="z", text="x", username=igapi.HANDLE, timestamp="2027-01-05T11:00:00+0000")])
        self.assertIn("REFUSED", self.reply_(dict(comment_id="k0", action="reply", text="hi"))); self.assertEqual(self.ig.sent, [])
    def test_reply_limits(self):
        self.comments(25)[24]["username"] = igapi.HANDLE
        for t in ("x" * 301, "see https://a.b", "go to foo.com", "foo . com", "bit.ly/x", "@bob hi", " "):
            self.assertIn("REFUSED", self.reply_(dict(comment_id="k0", action="reply", text=t)), t)
        self.assertEqual(self.ig.sent, [])
        self.assertIn("REFUSED k24", self.reply_(dict(comment_id="k24", action="reply", text="me")))
        self.assertIn("REFUSED zz", self.reply_(dict(comment_id="zz", action="hide")))
        o = self.reply_(*[dict(comment_id=f"k{i}", action="reply", text="That's it. To be sure, ask me.") for i in range(24)])
        self.assertEqual(len(self.ig.sent), 20); self.assertIn("per-run limit", o)
    def test_reply_dry_and_hide(self):
        self.comments(); d = dict(comment_id="k0", action="hide")
        self.assertIn("WOULD HIDE", self.reply_(d, args=("--dry",))); self.assertEqual(self.ig.sent, [])
        self.assertIn("HIDDEN", self.reply_(d)); self.assertEqual(self.ig.sent, [("k0", "HIDE")])
    def test_list_has_no_names(self):
        self.comments(); p = "/tmp/kook_l.json"; self.run_("list", p, mod=reply); self.assertNotIn("someone", open(p).read())


if __name__ == "__main__": unittest.main()
