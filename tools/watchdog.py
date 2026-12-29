"""Is the company still running? Used by the daily watchdog task, which does not depend on the other tasks.
  python3 tools/watchdog.py     # run in a fresh clone of `media`; no token needed
Prints OK, or ALERT with what is wrong. Each problem alerts on one day only: the windows below are 24 h wide
and the watchdog runs once a day, so no memory is needed."""
import datetime as dt, subprocess, sys
import sched
from publish import posted_on


def problems(s, last_commit, now):
    out = []; age = (now - last_commit).total_seconds() / 3600
    if 26 <= age < 50: out.append(f"no run has saved anything for {age:.0f} h (last push {last_commit:%m-%d %H:%M} UTC)")
    today = (now + dt.timedelta(hours=9)).date(); days = {posted_on(x) for x in s if x["status"] == "published"}
    gone = [(today - dt.timedelta(days=i)).isoformat() not in days for i in range(3)]
    if gone == [True, True, False]: out.append("nothing was posted yesterday or today")
    return out


if __name__ == "__main__":
    t = int(subprocess.check_output(["git", "-C", sched.ROOT, "log", "-1", "--format=%ct"]))
    p = problems(sched.load(), dt.datetime.fromtimestamp(t, dt.timezone.utc), dt.datetime.now(dt.timezone.utc))
    print("ALERT " + "; ".join(p) if p else "OK")
