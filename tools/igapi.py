"""Shared Instagram Graph API client. Every response loses `paging` (it embeds the token) and
every error text is redacted before it can be printed or stored."""
import json, os, re, time, urllib.error, urllib.parse, urllib.request

API = "https://graph.facebook.com/v25.0"
REPO = "pilmoon903/kook-media"
BRANCH = os.environ.get("MEDIA_BRANCH", "media")
HANDLE = "kook_kook.zip"
ROOT = os.environ.get("KOOK_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAUSE = os.path.join(ROOT, "ops", "PAUSE")


def redact(s):
    s = str(s)
    t = os.environ.get("IG_ACCESS_TOKEN")
    if t:
        s = s.replace(t, "***").replace(urllib.parse.quote(t, safe=""), "***")
    s = re.sub(r"(access_token[\"'=:\s%3D]+)[^\s\"'&,}]+", r"\1***", s)
    return re.sub(r"\b(EAA|IG[A-Z]{2,})[A-Za-z0-9_\-|]{16,}", "***", s)


def strip_paging(o):
    if isinstance(o, dict):
        return {k: strip_paging(v) for k, v in o.items() if k != "paging"}
    return [strip_paging(v) for v in o] if isinstance(o, list) else o


class ApiError(Exception):
    def __init__(self, msg, code=None, status=None):
        super().__init__(redact(msg)); self.code = code; self.status = status

    @property
    def needs_pause(self):
        """Token dead or developer account blocked: nothing will work until a person fixes it."""
        return self.code == 190 or "API access blocked" in str(self)


def _open(req, timeout=60):   # single network exit; tests replace this
    return urllib.request.urlopen(req, timeout=timeout)


def _once(method, path, params):
    data = urllib.parse.urlencode({**params, "access_token": os.environ["IG_ACCESS_TOKEN"]}).encode()
    url = f"{API}/{path}"
    req = urllib.request.Request(url + "?" + data.decode()) if method == "GET" \
        else urllib.request.Request(url, data=data, method=method)
    try:
        with _open(req) as r:
            return strip_paging(json.load(r))
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        try: code = json.loads(body)["error"].get("code")
        except Exception: code = None
        raise ApiError(f"API error {e.code} on {method} {path}: {body}", code, e.code) from None
    except (OSError, ValueError) as e:   # URLError, timeout, reset, bad JSON
        raise ApiError(f"network error on {method} {path}: {e}") from None


def call(method, path, **params):
    """GETs are retried on network/5xx errors. POSTs never are: the first one may have worked."""
    for i in range(3 if method == "GET" else 1):
        try:
            return _once(method, path, params)
        except ApiError as e:
            if method != "GET" or i == 2 or (e.status and e.status < 500): raise
            time.sleep(3 * (i + 1))


def ig_user_id():
    return os.environ.get("IG_USER_ID", "17841423400224093")  # @kook_kook.zip


def write_pause(reason):
    os.makedirs(os.path.dirname(PAUSE), exist_ok=True)
    with open(PAUSE, "w", encoding="utf-8") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M UTC ", time.gmtime()) + redact(reason)[:600] + "\n")
    print("PAUSE_WRITTEN ops/PAUSE")
