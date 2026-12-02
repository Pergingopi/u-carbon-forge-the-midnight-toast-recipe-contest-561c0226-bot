#!/usr/bin/env python3
"""Midnight toast recipe writer for the make.fun bounty.

Produces ``entry.txt`` inside the requested output directory: one short
recipe built on a single thick slice of white bread dressed with four
ordinary pantry staples (salted butter, honey, chilli flakes, and
flaky sea salt).

Run it like this::

    python3 main.py [output_dir]

With no directory on the command line the writer falls back to
``/output``.

The destination folder is treated as sacred ground: it is created
when missing and only ever emptied, never deleted, because the
grading harness mounts it.
"""

import os
import sys

ENTRY_TEXT = (
    "Midnight Hot-Honey Butter Toast \u2014 one thick slice of white bread, "
    "toasted until golden at the edges and soft in the middle. "
    "Spread it with 1 tbsp salted butter so it melts into every crumb. "
    "Drizzle over 1 tsp honey, scatter a pinch of chilli flakes, "
    "and finish with a pinch of flaky sea salt. "
    "The butter turns silky, the honey goes warm and runny, "
    "the chilli wakes it up, and the salt makes it sing. "
    "Two minutes, one pan, no washing up worth mentioning. "
    "Eat it standing in the kitchen light, while it is still crackling."
)

DEFAULT_OUTPUT_DIR = "/output"
ENTRY_FILENAME = "entry.txt"
ENTRY_FILE_MODE = 0o644


def pick_output_dir(argv):
    """Return the output directory named on the command line, or the default."""
    return argv[1] if len(argv) > 1 else DEFAULT_OUTPUT_DIR


def _delete_tree(path):
    """Recursively remove the real directory tree rooted at *path*."""
    for root, dirs, files in os.walk(path, topdown=False):
        for name in files:
            os.remove(os.path.join(root, name))
        for name in dirs:
            os.rmdir(os.path.join(root, name))
    os.rmdir(path)


def _clear_child(path):
    """Remove one child of the output directory, file or folder alike.

    Symlinks are unlinked rather than followed, so a link pointing at
    a directory never takes its target down with it.
    """
    if os.path.isdir(path) and not os.path.islink(path):
        _delete_tree(path)
    else:
        os.remove(path)


def empty_output_dir(output_dir):
    """Create *output_dir* when missing, then wipe everything inside it.

    The directory itself is left standing: the grader may have mounted
    it, and deleting a mount point breaks the run.
    """
    os.makedirs(output_dir, exist_ok=True)
    for child in os.listdir(output_dir):
        _clear_child(os.path.join(output_dir, child))


def write_entry(output_dir):
    """Write the recipe to ``entry.txt`` and make it world-readable.

    The file is written as UTF-8 with Unix line endings, and its mode
    is set explicitly so the grader, running as a different user, can
    read it.
    """
    entry_path = os.path.join(output_dir, ENTRY_FILENAME)
    with open(entry_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(ENTRY_TEXT)
    os.chmod(entry_path, ENTRY_FILE_MODE)
    return entry_path


def run(argv):
    """Empty the output directory, then write the recipe into it."""
    output_dir = pick_output_dir(argv)
    empty_output_dir(output_dir)
    write_entry(output_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(run(sys.argv))
