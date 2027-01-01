#!/usr/bin/env python3
"""Fast rollback snapshots (APFS copy-on-write clones: instant, no compression, almost no extra disk).
  python3 scripts/snapshot.py make <slug> <step> "<reason>" <path> [<path> ...]   paths are root-relative (books/<slug>, library, src, ...)
  python3 scripts/snapshot.py restore <snapshot-dir>                              snapshots the current state first, then restores the paths held
  python3 scripts/snapshot.py size <snapshot-dir> ...                             file count + size
Snapshots live in backups/snap/<slug>-<step>-<timestamp>/ and are logged in backups/BACKUPS.md.
Old .tgz backups still restore with: tar xzf backups/<file>.tgz"""
import os, shutil, subprocess, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
SNAP = "backups/snap"


def clone(src, dst):
    os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
    if subprocess.run(["cp", "-cR", src, dst], stderr=subprocess.DEVNULL).returncode != 0:
        shutil.rmtree(dst, ignore_errors=True)
        subprocess.run(["cp", "-R", src, dst], check=True)


def held(snap):
    """root-relative paths a snapshot holds, exactly as given to make (read from .paths)"""
    if os.path.exists(f"{snap}/.paths"):
        return [l.rstrip("\n") for l in open(f"{snap}/.paths") if l.strip()]
    out = []
    for top in sorted(os.listdir(snap)):
        p = os.path.join(snap, top)
        if top == "books" and os.path.isdir(p):
            out += [f"books/{b}" for b in sorted(os.listdir(p))]
        else:
            out.append(top)
    return out


def make(slug, step, reason, paths):
    for p in paths:
        if p.startswith("/") or ".." in p.split("/"):
            sys.exit(f"use root-relative paths: {p}")
        if not os.path.exists(p):
            sys.exit(f"missing: {p}")
    d = f"{SNAP}/{slug}-{step}-{time.strftime('%Y%m%d-%H%M%S')}"
    for p in paths:
        clone(p.rstrip("/"), f"{d}/{p.rstrip('/')}")
    with open(f"{d}/.paths", "w") as f:
        f.write("\n".join(p.rstrip("/") for p in paths) + "\n")
    with open("backups/BACKUPS.md", "a") as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} | {d}/ | {' '.join(paths)} | {reason} | snapshot\n")
    print(d)
    return d


def restore(d):
    d = d.rstrip("/")
    if not os.path.isdir(d):
        sys.exit(f"no such snapshot: {d}")
    items = held(d)
    now = [i for i in items if os.path.exists(i)]
    if now:
        make("rollback", "before-restore", f"auto snapshot before restoring {os.path.basename(d)}", now)
    for i in items:
        if os.path.isdir(f"{d}/{i}"):
            os.makedirs(i, exist_ok=True)
            subprocess.run(["rsync", "-a", "--delete", f"{d}/{i}/", f"{i}/"], check=True)
        else:
            shutil.copy2(f"{d}/{i}", i)
    print("restored:", " ".join(items))


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 5 and a[0] == "make":
        make(a[1], a[2], a[3], a[4:])
    elif len(a) == 2 and a[0] == "restore":
        restore(a[1])
    elif len(a) >= 2 and a[0] == "size":
        for d in a[1:]:
            n = sum(len(f) for _, _, f in os.walk(d))
            print(d, n, "files", subprocess.run(["du", "-sh", d], capture_output=True, text=True).stdout.split()[0])
    else:
        sys.exit(__doc__)
