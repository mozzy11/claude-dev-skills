"""Check a Transifex PR's locale files against en.json, as data.

Usage: python3 -I tx_check.py <repo> <base ref> <head ref>

For every locale JSON the diff changes it prints: a parse error, keys that
en.json does not have, and changed values whose ICU arguments differ from
en.json's. Arguments are read with a small ICU parser, so translated plural
or select branch text (`one {sample}` -> `one {specimen}`) is not an argument;
a renamed argument (`{sample}` -> `{specimen}`) is. Exit 1 when any problem
is found.
"""
import json
import subprocess
import sys

BRANCHED = {"plural", "select", "selectordinal"}


def _skip_ws(s, i):
    while i < len(s) and s[i].isspace():
        i += 1
    return i


def _text(s, i, args, stop_at_close):
    while i < len(s):
        c = s[i]
        if c == "'" and i + 1 < len(s) and s[i + 1] in "{}'":
            end = s.find("'", i + 1)
            i = len(s) if end < 0 else end + 1
            continue
        if c == "{":
            i = _argument(s, i + 1, args)
            continue
        if c == "}" and stop_at_close:
            return i + 1
        i += 1
    return i


def _argument(s, i, args):
    i = _skip_ws(s, i)
    start = i
    while i < len(s) and s[i] not in ",}" and not s[i].isspace():
        i += 1
    args.add(s[start:i])
    i = _skip_ws(s, i)
    if i < len(s) and s[i] == "}":
        return i + 1
    i += 1
    i = _skip_ws(s, i)
    start = i
    while i < len(s) and s[i] not in ",}" and not s[i].isspace():
        i += 1
    kind = s[start:i]
    i = _skip_ws(s, i)
    if kind not in BRANCHED:
        depth = 1
        while i < len(s) and depth:
            depth += {"{": 1, "}": -1}.get(s[i], 0)
            i += 1
        return i
    if i < len(s) and s[i] == ",":
        i += 1
    while i < len(s):
        i = _skip_ws(s, i)
        if i >= len(s) or s[i] == "}":
            return i + 1
        while i < len(s) and s[i] != "{" and not s[i].isspace():
            i += 1
        i = _skip_ws(s, i)
        if i < len(s) and s[i] == "{":
            i = _text(s, i + 1, args, True)
    return i


def arguments(value):
    if not isinstance(value, str):
        return set()
    args = set()
    _text(value, 0, args, False)
    return args


def show(repo, ref, path):
    p = subprocess.run(["git", "-C", repo, "show", f"{ref}:{path}"], capture_output=True, text=True)
    return p.stdout if p.returncode == 0 else None


def main():
    repo, base, head = sys.argv[1:4]
    files = subprocess.run(
        ["git", "-C", repo, "diff", "--name-only", base, head, "--", "frontend/src/languages"],
        capture_output=True, text=True).stdout.split()
    en = json.loads(show(repo, head, "frontend/src/languages/en.json"))
    problems = 0
    for f in files:
        if f.endswith("/en.json"):
            print(f"{f}: the English source changed")
            problems += 1
            continue
        try:
            data = json.loads(show(repo, head, f) or "")
        except ValueError as e:
            print(f"{f}: parse error {e}")
            problems += 1
            continue
        old_raw = show(repo, base, f)
        old = json.loads(old_raw) if old_raw else {}
        extra = sorted(k for k in data if k not in en)
        changed = [k for k in data if data[k] != old.get(k)]
        mismatched = [(k, sorted(arguments(en[k])), sorted(arguments(data[k])))
                      for k in changed if k in en and arguments(en[k]) != arguments(data[k])]
        print(f"{f}: {len(data)} keys, {len(changed)} changed, {len(extra)} not in en.json, "
              f"{len(mismatched)} argument mismatches")
        for k in extra[:10]:
            print(f"    not in en.json: {k}")
        for k, a, b in mismatched[:20]:
            print(f"    {k}: en.json {a}, this file {b}")
        problems += len(extra) + len(mismatched)
    print(f"problems: {problems}")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
