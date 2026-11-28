#!/usr/bin/env python3
"""news-27 b205 — entry runner (STDLIB ONLY).

Copies the pre-rendered entry.png from this repo into the grader output
directory. Deliberately boring: no image work here, no temp files, no
folder chmods. The grader may run as an unprivileged user (e.g. nobody),
so the output file must be world-readable and the output folder must be
left exactly as the grader made it.

Rules baked in from past rejections (do not "improve" these):
  - stdlib only: os + shutil. PIL / numpy / tempfile are NOT available in
    the grader environment and importing them fails the run.
  - shutil.copyfile(src, dst) DIRECTLY. tempfile.mkstemp() creates a
    0600 file that the scorer cannot read, and os.replace() keeps that
    mode -- that exact pattern got a past entry rejected.
  - os.chmod ONLY on the destination FILE (0644). Never chmod the output
    folder or any parent: the grader runs as nobody and a chmod on a
    folder it does not own raises PermissionError.
  - Destination is os.path.join(os.environ.get('MAKEFUN_OUTPUT_DIR',
    'out'), 'entry.png'). Never write next to main.py: the repo is
    read-only for the grader and that raises PermissionError.
  - No use-before-assign anywhere: every name is bound before use on
    every path, including the error path.
"""
import os
import shutil
import stat


def entry_source():
    """Absolute path of entry.png sitting next to this file."""
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    return src


def output_path():
    """Grader output file. Env var wins; 'out' is the local default."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    dst = os.path.join(out_dir, "entry.png")
    return out_dir, dst


def main():
    src = entry_source()
    out_dir, dst = output_path()
    if not os.path.isfile(src):
        raise SystemExit("entry.png missing next to main.py: " + src)
    # The grader normally creates the output dir already; exist_ok=True
    # only covers the local-run case and never touches its permissions.
    os.makedirs(out_dir, exist_ok=True)
    # Direct copy: copyfile preserves no stray mode bits of its own, and
    # the explicit chmod below pins the destination to 0644 so any user
    # (including the scorer) can read it.
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)
    # Pin the mode down: the scorer reads this file as another user, so
    # verify the permission bits we just set are really 0644.
    mode = stat.S_IMODE(os.stat(dst).st_mode)
    if mode != 0o644:
        raise SystemExit("entry.png mode is %o, expected 644: %s"
                         % (mode, dst))
    # Read-back sanity: the file we just wrote must be non-empty.
    size = os.path.getsize(dst)
    if size <= 0:
        raise SystemExit("copied entry.png is empty: " + dst)
    print("copied %s -> %s (%d bytes)" % (src, dst, size))


if __name__ == "__main__":
    main()
