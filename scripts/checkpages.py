#!/usr/bin/env python3
"""Run the three page checks (build.py --check, plaincheck, vizcheck) on many pages at once, one process each.
  python3 scripts/checkpages.py books/<slug>/content/<file>.html [more files ...]   -> per-file OK or the problems (exit 1 if any)
  python3 scripts/checkpages.py --book <slug>                                      -> every content page of the book
  python3 scripts/checkpages.py --whole                                            -> plaincheck --all, vizcheck --all, qa.py in parallel
Same checks and same rules as running them one by one, only faster."""
import glob, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
PY = sys.executable


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    return cmd, r.returncode, (r.stdout + r.stderr).strip()


def main(a):
    whole = a[:1] == ["--whole"]
    if whole:
        jobs = [[PY, "scripts/plaincheck.py", "--all"], [PY, "scripts/vizcheck.py", "--all"], [PY, "scripts/qa.py"]]
    else:
        plain = None
        if a[:1] == ["--book"] and len(a) == 2:
            # same page sets as the --all modes: authored pages (ch*.html); plaincheck only the section pages (ch*-*-*.html)
            a = sorted(glob.glob(f"books/{a[1]}/content/ch*.html"))
            plain = set(glob.glob(f"{os.path.dirname(a[0])}/ch*-*-*.html")) if a else set()
        if not a:
            sys.exit(__doc__)
        jobs = [[PY, "scripts/build.py", "--check", f] for f in a] + [[PY, "scripts/vizcheck.py", f] for f in a] + \
               [[PY, "scripts/plaincheck.py", f] for f in a if plain is None or f in plain]
    with ThreadPoolExecutor(max_workers=min(len(jobs), os.cpu_count() or 4)) as ex:
        res = list(ex.map(run, jobs))
    bad = 0
    if whole:
        for cmd, rc, out in res:
            print("==", " ".join(cmd[1:]) + "\n" + out)
            bad += rc != 0
    else:
        by = {}
        for cmd, rc, out in res:
            by.setdefault(cmd[-1], []).append((os.path.basename(cmd[1]).replace(".py", ""), rc, out))
        for f in a:
            fails = [(n, out) for n, rc, out in by[f] if rc != 0]
            print(f"== {f}: {'OK' if not fails else 'PROBLEMS'}")
            for n, out in fails:
                print(f"   [{n}]\n" + "\n".join("   " + l for l in out.splitlines()))
                bad += 1
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
