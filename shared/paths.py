#!/usr/bin/env python3
"""Find the folders the skills work in, so no skill carries one machine's paths.

  paths.py                      print all: app, docker, work, skills
  paths.py app                  print one path only (for scripts)
  paths.py save app=/some/path  remember a choice in paths.local.json (not committed)

  app     the OpenELIS-Global-2 checkout          env OE_APP_REPO
  docker  the openelis-docker checkout            env OE_DOCKER_REPO
  work    durable run state, logs and helpers     env OE_WORK_DIR
  skills  this repository

Each is looked up in this order: the environment variable, the saved choice, the
checkout the current directory is in, then a search of the home folder for a
clone whose remote is that repository. A single hit is saved. With several, or
none, it exits 3 and says what to run. work falls back to the nearest
claude-work folder beside or above the app checkout, else <app's parent>/claude-work.
"""
import json
import os
import re
import sys
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1]
SAVED = Path(os.environ.get("OE_SKILLS_PATHS") or SKILLS / "paths.local.json")
REPOS = {"app": ("OpenELIS-Global-2", "OE_APP_REPO"), "docker": ("openelis-docker", "OE_DOCKER_REPO")}
NAMES = ("app", "docker", "work", "skills")
SKIP = {"node_modules", "target", "Library", "Applications", "Pictures", "Music", "Movies", "claude-work"}
DEPTH = 7


class NotFound(Exception):
    pass


def saved():
    try:
        return json.loads(SAVED.read_text())
    except FileNotFoundError:
        return {}


def save(name, path):
    data = saved()
    data[name] = str(path)
    SAVED.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")


def is_clone(folder, repo):
    """True when folder is a clone (not a worktree) with a remote of that repository."""
    try:
        config = (Path(folder) / ".git" / "config").read_text(errors="replace")
    except OSError:
        return False
    return bool(re.search(r"^\s*url\s*=.*[/:]" + re.escape(repo) + r"(?:\.git)?/?\s*$", config, re.M))


def search(repo):
    home, hits = str(Path.home()), []
    for folder, dirs, _ in os.walk(home):
        if ".git" in dirs:
            if is_clone(folder, repo):
                hits.append(Path(folder))
            dirs[:] = []
        elif folder[len(home):].count(os.sep) >= DEPTH:
            dirs[:] = []
        else:
            dirs[:] = [d for d in dirs if d not in SKIP and not d.startswith(".")]
    return sorted(hits)


def checkout(name):
    repo, var = REPOS[name]
    if os.environ.get(var):
        path = Path(os.environ[var]).expanduser()
        if not path.is_dir():
            raise NotFound(f"{var} is {path}, which is not a folder")
        return path
    known = saved().get(name)
    if known and Path(known).is_dir():
        return Path(known)
    here = Path.cwd()
    for folder in (here, *here.parents):
        if is_clone(folder, repo) and "claude-work" not in folder.parts:
            return folder
    hits = search(repo)
    if len(hits) == 1:
        save(name, hits[0])
        return hits[0]
    fix = f"python3 -I {Path(__file__).resolve()} save {name}=<path>"
    if hits:
        raise NotFound(f"several {repo} clones; save the one to use with `{fix}`:\n  " + "\n  ".join(map(str, hits)))
    raise NotFound(f"no {repo} clone found; clone https://github.com/DIGI-UW/{repo}.git, or name it with `{fix}`")


def find(name):
    if name == "skills":
        return SKILLS
    if name in REPOS:
        return checkout(name)
    if name != "work":
        raise NotFound(f"unknown name {name}; use one of {', '.join(NAMES)}")
    chosen = os.environ.get("OE_WORK_DIR") or saved().get("work")
    if chosen:
        return Path(chosen).expanduser()
    app = checkout("app")
    for folder in app.parents:
        if (folder / "claude-work").is_dir():
            return folder / "claude-work"
        if folder == Path.home():
            break
    return app.parent / "claude-work"


def load_config(path):
    """A skill's config.json, its state_home placed in the work folder unless it is absolute."""
    cfg = json.loads(Path(path).read_text())
    home = Path(cfg["state_home"]).expanduser()
    if not home.is_absolute():
        home = find("work") / home
    cfg["state_home"] = str(home)
    return cfg


def main(args):
    if args[:1] == ["save"] and len(args) > 1:
        for pair in args[1:]:
            name, _, value = pair.partition("=")
            path = Path(value).expanduser().resolve()
            if name not in ("app", "docker", "work") or not value or not path.is_dir():
                raise NotFound(f"cannot save {pair}: use app=, docker= or work= with an existing folder")
            save(name, path)
        args = []
    if args:
        print(find(args[0]))
        return 0
    rc = 0
    for name in NAMES:
        try:
            print(f"{name}={find(name)}")
        except NotFound as e:
            print(f"{name}: {e}", file=sys.stderr)
            rc = 3
    return rc


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except NotFound as e:
        print(e, file=sys.stderr)
        sys.exit(3)
