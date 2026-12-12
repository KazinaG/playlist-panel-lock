#!/usr/bin/env python3
"""v1.3.18 release: replace main with a fresh parentless commit
containing the current repo/ tree, keeping the single-commit history
shape decided in DECISIONS section 12. Force-updates
refs/heads/main via the Git Data API."""
import base64
import json
import os
import sys
import urllib.error
import urllib.request

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response

OWNER = "KazinaG"
REPO = "playlist-panel-lock"
ROOT = "/home/hatch/workspace/playlist-panel-lock/repo"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused, verify the endpoint")


def api(method, path, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request("https://api.github.com" + path, data=data, method=method)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    if data:
        req.add_header("Content-Type", "application/json")
    add_surrogate_to_request(req, "custom.github-pat", allowed_hosts=["api.github.com"])
    opener = urllib.request.build_opener(NoRedirect())
    try:
        with opener.open(req, timeout=60) as resp:
            return resp.status, read_json_response(resp)
    except urllib.error.HTTPError as e:
        try:
            body = read_json_response(e)
        except Exception:
            body = None
        return e.code, body


def main():
    s, b = api("GET", f"/repos/{OWNER}/{REPO}")
    print("repo:", s, "forks:", b.get("forks_count") if isinstance(b, dict) else None,
          "size(KB):", b.get("size") if isinstance(b, dict) else None)

    tree_items = []
    for dirpath, _dirs, files in os.walk(ROOT):
        for fn in sorted(files):
            if "__pycache__" in dirpath or fn.endswith(".pyc"):
                continue
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, ROOT)
            with open(full, "rb") as f:
                content = base64.b64encode(f.read()).decode()
            s, b = api("POST", f"/repos/{OWNER}/{REPO}/git/blobs",
                       {"content": content, "encoding": "base64"})
            if s != 201:
                print("blob failed", rel, s, json.dumps(b, ensure_ascii=False)[:500])
                return 1
            tree_items.append({"path": rel, "mode": "100644", "type": "blob", "sha": b["sha"]})
    print("blobs ok:", len(tree_items))

    s, b = api("POST", f"/repos/{OWNER}/{REPO}/git/trees", {"tree": tree_items})
    print("tree:", s)
    if s != 201:
        print(json.dumps(b, ensure_ascii=False)[:1000]); return 1
    tree_sha = b["sha"]

    s, b = api("POST", f"/repos/{OWNER}/{REPO}/git/commits", {
        "message": "Playlist Panel Lock v1.3.18: name and short description reworked for store discovery, following the reach research memo (DECISIONS section 47). English name becomes 'Playlist Panel Lock for YouTube™' (32 chars): the memo's preferred 58-char title exceeds the 45-char manifest name limit, so the symptom phrase moves to the summary, and the name takes the 'for YouTube™' shape approved in DECISIONS section 16, with the attribution line already present in the detailed description. Japanese name becomes 'プレイリストロック for YouTube™ ― 誤ドラッグ防止' (32 chars), same shape plus the decided Japanese symptom phrase. English summary (128 chars) now leads with the symptom words users search: 'Lock YouTube's playlist panel so scrolling or a misclick can't drag videos into a new order. Watch Later too. No data collected.' Japanese summary (75 chars) carries the same symptom vocabulary. Changes are the two messages.json files and the version only; no code or assets are touched.",
        "tree": tree_sha,
        "parents": [],
    })
    print("commit:", s)
    if s != 201:
        print(json.dumps(b, ensure_ascii=False)[:1000]); return 1
    commit_sha = b["sha"]

    s, b = api("PATCH", f"/repos/{OWNER}/{REPO}/git/refs/heads/main",
               {"sha": commit_sha, "force": True})
    print("ref update (force):", s)
    if s != 200:
        print(json.dumps(b, ensure_ascii=False)[:1000]); return 1

    # verify: commit list should be exactly 1, manifest version 1.3.18, default_locale en,
    # remote names/descriptions within limits (name <= 45, description <= 132)
    s, b = api("GET", f"/repos/{OWNER}/{REPO}/commits?per_page=10")
    print("commits on main:", len(b) if isinstance(b, list) else b)
    s, b = api("GET", f"/repos/{OWNER}/{REPO}/contents/extension/manifest.json")
    if s == 200:
        import base64 as b64
        m = json.loads(b64.b64decode(b["content"]))
        print("remote manifest version:", m["version"], "default_locale:", m["default_locale"])
    for loc in ("en", "ja"):
        s, b = api("GET", f"/repos/{OWNER}/{REPO}/contents/extension/_locales/{loc}/messages.json")
        if s == 200:
            import base64 as b64
            msgs = json.loads(b64.b64decode(b["content"]))
            name = msgs["extName"]["message"]
            desc = msgs["extDescription"]["message"]
            print(f"remote {loc} name chars:", len(name), "|", name)
            print(f"remote {loc} description chars:", len(desc))
    print("DONE https://github.com/%s/%s commit %s" % (OWNER, REPO, commit_sha))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
