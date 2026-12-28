#!/usr/bin/env python3
"""Host a PR walk's screenshots and print the markdown that embeds them in the review.

GitHub has no API for comment attachments, so the images are committed under
<folder>/pr<N>/ of the public repository that resolve-issue's
claude-work/bin/pr-shot.sh also uses (config.json screenshots.host_repo, .branch,
.folder; it holds no workflows, so no Actions run). All images of one call go in
one commit, and the markdown pins each image to that commit, so a link never
changes or breaks, unlike a branch URL whose file a later upload replaces.

  pr_screens.py <pr> --shot <image> "<Screen>: <what it shows>" [--shot ...] [--out <file>] [--dry-run]
  pr_screens.py --check     # upload a 1-pixel PNG to <folder>/_selftest/ and confirm it is served

User, 2026-12-24: "attach screen shots where there are ui changes or new screen
shots for a valid PR with valid issue" (SKILL.md §2a step 3).
"""

from __future__ import annotations

import argparse
import base64
import json
import re
import struct
import subprocess
import sys
import time
import urllib.request
import zlib
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT / "config.json").read_text())
SC = CFG["screenshots"]
DASHES = ("\u2014", "\u2013")
KINDS = ((b"\x89PNG\r\n\x1a\n", "png"), (b"\xff\xd8\xff", "jpg"), (b"GIF87a", "gif"), (b"GIF89a", "gif"))


def die(msg: str) -> None:
    print(msg, file=sys.stderr)
    sys.exit(2)


def sniff(data: bytes) -> str | None:
    for magic, ext in KINDS:
        if data.startswith(magic):
            return ext
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp"
    return None


def slug(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s[:48].rstrip("-") or "screen"


def caption_problem(caption: str) -> str | None:
    if not caption.strip():
        return "is empty"
    if any(d in caption for d in DASHES):
        return "contains an em or en dash (the review body check refuses it)"
    if re.search(r"[\[\]()]", caption):
        return "contains brackets, which break the image markdown"
    screen, sep, shows = caption.partition(":")
    if not (sep and re.search(r"[A-Za-z]", screen) and shows.strip()):
        return 'does not name the screen; write "<Screen>: <what it shows>", e.g. "Login page: error after a wrong password"'
    if re.match(r"\s*(before|after|screen ?shot|image|picture|figure)\b[\s\d]*(,|$)", screen, re.I):
        return 'does not start with the screen\'s name; write e.g. "Add Order, before: no warning"'
    return None


def plan(folder: str, shots: list[tuple[str, str]], stamp: str) -> list[dict]:
    """One entry per image: repository path, caption and bytes; refuses anything that is not a small image."""
    out = []
    for i, (img, caption) in enumerate(shots, 1):
        p = Path(img)
        if not p.is_file():
            die(f"refused: {img} is not a file")
        bad = caption_problem(caption)
        if bad:
            die(f"refused: the caption for {img} {bad}")
        data = p.read_bytes()
        if len(data) > SC["max_bytes"]:
            die(f"refused: {img} is {len(data)} bytes, over {SC['max_bytes']}; screenshot the changed element, not the full page")
        ext = sniff(data)
        if not ext:
            die(f"refused: {img} is not a PNG, JPEG, GIF or WebP image")
        out.append({"path": f"{folder}/{stamp}-{i:02d}-{slug(caption)}.{ext}", "caption": caption.strip(), "data": data})
    return out


def api(method: str, path: str, body: dict | None = None, check: bool = True):
    args = ["gh", "api", "-X", method, path]
    if body is not None:
        args += ["--input", "-"]
    p = subprocess.run(args, input=json.dumps(body) if body is not None else None, capture_output=True, text=True)
    if p.returncode != 0:
        if check:
            die(f"gh api {method} {path}: {(p.stderr or p.stdout).strip()[:400]}")
        return None
    return json.loads(p.stdout) if p.stdout.strip() else None


def branch_head(host: str, branch: str) -> str | None:
    ref = api("GET", f"repos/{host}/git/ref/heads/{branch}", check=False)
    return ((ref or {}).get("object") or {}).get("sha")


def create_branch(host: str, branch: str) -> str:
    readme = ("Screenshots embedded in pull request reviews. One folder per pull request; "
              "each review links its images at a fixed commit.\n")
    blob = api("POST", f"repos/{host}/git/blobs", {"content": readme, "encoding": "utf-8"})["sha"]
    tree = api("POST", f"repos/{host}/git/trees",
               {"tree": [{"path": "README.md", "mode": "100644", "type": "blob", "sha": blob}]})["sha"]
    commit = api("POST", f"repos/{host}/git/commits",
                 {"message": "Start the review screenshots branch", "tree": tree, "parents": []})["sha"]
    api("POST", f"repos/{host}/git/refs", {"ref": f"refs/heads/{branch}", "sha": commit})
    return commit


def upload(host: str, branch: str, items: list[dict], message: str) -> str:
    blobs = [api("POST", f"repos/{host}/git/blobs",
                 {"content": base64.b64encode(it["data"]).decode(), "encoding": "base64"})["sha"] for it in items]
    for attempt in range(2):
        parent = branch_head(host, branch) or create_branch(host, branch)
        base = api("GET", f"repos/{host}/git/commits/{parent}")["tree"]["sha"]
        tree = api("POST", f"repos/{host}/git/trees", {"base_tree": base, "tree": [
            {"path": it["path"], "mode": "100644", "type": "blob", "sha": b} for it, b in zip(items, blobs)]})["sha"]
        commit = api("POST", f"repos/{host}/git/commits", {"message": message, "tree": tree, "parents": [parent]})["sha"]
        if api("PATCH", f"repos/{host}/git/refs/heads/{branch}", {"sha": commit, "force": False}, check=attempt == 1):
            return commit
    die("the branch moved twice during the upload; run it again")


def raw_url(host: str, commit: str, path: str) -> str:
    return f"https://raw.githubusercontent.com/{host}/{commit}/{path}"


def served(url: str, tries: int = 6) -> str | None:
    """None when the URL serves an image, else what it served."""
    last = "no answer"
    for i in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=20) as r:
                ctype = r.headers.get("Content-Type", "")
                if r.status == 200 and ctype.startswith("image/") and sniff(r.read(16)):
                    return None
                last = f"HTTP {r.status} {ctype}"
        except Exception as e:  # noqa: BLE001
            last = str(e)
        time.sleep(2 * (i + 1))
    return last


def markdown(host: str, commit: str, items: list[dict]) -> str:
    return "\n".join(f"**{it['caption']}**\n\n![{it['caption']}]({raw_url(host, commit, it['path'])})\n" for it in items)


def tiny_png() -> bytes:
    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"\x00\x0f\x62\xfe")) + chunk(b"IEND", b""))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pr", nargs="?", type=int, help="pull request number in config.json repos[0]")
    ap.add_argument("--shot", nargs=2, action="append", metavar=("IMAGE", "CAPTION"), default=[])
    ap.add_argument("--out", help="also write the markdown to this file")
    ap.add_argument("--dry-run", action="store_true", help="validate and print the plan; upload nothing")
    ap.add_argument("--check", action="store_true", help="upload a 1-pixel PNG to _selftest/ and confirm it is served")
    a = ap.parse_args()
    host, branch, folder, repo = SC["host_repo"], SC["branch"], SC["folder"], CFG["repos"][0]
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    hr = api("GET", f"repos/{host}", check=False)
    if not hr or hr.get("private"):
        die(f"refused: {host} is missing or private; the images must sit in a public repository with no workflows "
            "(claude-work/bin/pr-shot.sh creates it)")

    if a.check:
        items = [{"path": f"{folder}/_selftest/{stamp}.png", "caption": "self test", "data": tiny_png()}]
        commit = upload(host, branch, items, "Check the review screenshots branch")
        url = raw_url(host, commit, items[0]["path"])
        bad = served(url)
        print(f"{'FAIL' if bad else 'OK'} {url}" + (f": {bad}" if bad else ""))
        sys.exit(1 if bad else 0)

    if not a.pr or not a.shot:
        die("usage: pr_screens.py <pr> --shot <image> \"<caption>\" [--shot ...] [--out <file>] [--dry-run]")
    pr = api("GET", f"repos/{repo}/pulls/{a.pr}", check=False)
    if not pr:
        die(f"refused: {repo}#{a.pr} is not a pull request")
    items = plan(f"{folder}/pr{a.pr}", [(img, cap) for img, cap in a.shot], stamp)
    if a.dry_run:
        for it in items:
            print(f"would upload {len(it['data'])} bytes to {host}@{branch}:{it['path']} ({it['caption']})")
        return
    commit = upload(host, branch, items, f"Screenshots for {repo}#{a.pr}")
    failed = [(it["path"], why) for it in items if (why := served(raw_url(host, commit, it["path"])))]
    if failed:
        die("uploaded as " + commit[:9] + " but not served yet: " + "; ".join(f"{p}: {w}" for p, w in failed))
    md = markdown(host, commit, items)
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(md)
    print(md)
    print(f"uploaded {len(items)} image(s) for {repo}#{a.pr} as {host}@{commit[:9]}" + (f"; markdown in {a.out}" if a.out else ""),
          file=sys.stderr)


if __name__ == "__main__":
    main()
