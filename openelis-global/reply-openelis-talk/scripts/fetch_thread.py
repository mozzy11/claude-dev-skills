#!/usr/bin/env python3
"""Download one OpenELIS Talk thread: every post, every uploaded file, every link.

Usage: python3 -I fetch_thread.py <thread link or topic id> <empty output folder>

Prints the inventory the reply must be based on: the posts, the files to open
with Read, and the links to open. Exits 1 when the thread cannot be read, 2 when
a file could not be downloaded.
"""
import os
import re
import sys
import urllib.error
import urllib.request

BASE = "https://talk.openelis-global.org"
AGENT = "Mozilla/5.0 (compatible; forum-reader)"
POST = re.compile(r"^(\S+) \| (\d{4}-\d\d-\d\d \d\d:\d\d:\d\d UTC) \| #(\d+)\s*$", re.M)
UPLOAD = re.compile(r"upload://([A-Za-z0-9]+)(?:\.([A-Za-z0-9]+))?")
LINK = re.compile(r"https?://[^\s<>\"'\])]+")


def get(url):
    request = urllib.request.Request(url, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read(), response.headers.get_content_type()


def topic_id(text):
    if text.isdigit():
        return text
    match = re.search(r"/t/(?:[^/\s]*[^/\d\s][^/\s]*/)?(\d+)", text)
    if not match:
        sys.exit("no topic id in " + text)
    return match.group(1)


def read_posts(topic):
    pages = []
    while True:
        try:
            body, kind = get(f"{BASE}/raw/{topic}?page={len(pages) + 1}")
        except urllib.error.HTTPError as error:
            if pages and error.code == 404:
                break
            sys.exit(f"thread {topic} cannot be read: HTTP {error.code}")
        text = body.decode("utf-8", "replace")
        if not text.strip():
            break
        if kind == "text/html" or not POST.search(text):
            sys.exit(f"thread {topic} cannot be read: not a raw thread")
        pages.append(text)
        if len(POST.findall(text)) < 100:
            break
    if not pages:
        sys.exit(f"thread {topic} is private, deleted or empty")
    return "\n".join(pages)


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    topic, out = topic_id(sys.argv[1]), sys.argv[2]
    os.makedirs(out, exist_ok=True)
    if os.listdir(out):
        sys.exit(out + " is not empty")
    raw = read_posts(topic)
    raw_path = os.path.join(out, "raw.txt")
    with open(raw_path, "w", encoding="utf-8") as handle:
        handle.write(raw)

    heads = list(POST.finditer(raw))
    print(f"POSTS ({len(heads)}), read all of {raw_path}")
    files, links, failed = [], [], 0
    for index, head in enumerate(heads):
        end = heads[index + 1].start() if index + 1 < len(heads) else len(raw)
        body, number = raw[head.end():end], head.group(3)
        print(f"  #{number} {head.group(1)} {head.group(2)}")
        for name, extension in dict.fromkeys(UPLOAD.findall(body)):
            suffix = "." + extension if extension else ""
            path = os.path.join(out, f"post{number}-{len(files) + 1}{suffix}")
            try:
                data, _ = get(f"{BASE}/uploads/short-url/{name}{suffix}")
                with open(path, "wb") as handle:
                    handle.write(data)
                files.append(path)
            except (urllib.error.URLError, TimeoutError) as error:
                failed += 1
                files.append(f"FAILED post #{number} {name}{suffix}: {error}")
        for link in dict.fromkeys(item.rstrip(".,;:*`") for item in LINK.findall(body)):
            links.append(f"#{number} {link}")
    print(f"FILES ({len(files)}), open every one with Read")
    for path in files:
        print("  " + path)
    print(f"LINKS ({len(links)}), open every one")
    for link in links:
        print("  " + link)
    sys.exit(2 if failed else 0)


if __name__ == "__main__":
    main()
