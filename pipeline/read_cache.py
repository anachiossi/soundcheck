"""read_cache.py — remembers what the robot read in a PDF, so the same PDF is never read twice (Ana, 8 Dec: "check
why the email robot takes so long"). Every run read every PDF of the film's inbox again, several times: all the ODGs
since October, every sides file, the six episode scripts — 7 to 8 minutes a run, 3 seconds of it for the new email.

    @disk_cached("odg")
    def read_odg(path): …

The answer is kept in a file named after: what was read ("odg", "sides"…), the PDF's exact bytes (its fingerprint),
the other arguments, and the robot's own code (every pipeline/*.py file and the PDF library's version). So:
  • a PDF already read, with the same code → the kept answer, at once
  • the robot's code changed (a reader fixed) → every PDF is read again once, with the new code
  • a corrected PDF sent again → new bytes, read again
Only where READ_CACHE_DIR is set (the email robot on GitHub: .github/workflows/emails.yml keeps that folder between
runs, like the inbox). Unset (tests, the laptop): nothing is kept, every call reads the PDF, exactly as before.
A kept answer that can't be opened is read again; the cache never stops the robot.
Used by: the readers (read_odg*.py, read_crew*.py, read_sides.py, read_lines.py, read_pdl*.py, cue_lines.py,
sides_by_date.py)
"""

import functools
import hashlib
import os
import pickle
from pathlib import Path

_code_version = None


def code_version():
    """A fingerprint of the robot's code: every pipeline/*.py file, and the PDF library's version."""
    global _code_version
    if _code_version is None:
        digest = hashlib.sha1()
        for source in sorted(Path(__file__).parent.glob("*.py")):
            digest.update(source.name.encode())
            digest.update(source.read_bytes())
        try:
            import pymupdf
            digest.update(str(pymupdf.VersionBind).encode())
        except ImportError:
            pass
        _code_version = digest.hexdigest()[:16]
    return _code_version


def file_fingerprint(path):
    return hashlib.sha1(Path(path).read_bytes()).hexdigest()


def disk_cached(kind):
    """Decorator for a function whose first argument is a PDF path."""
    def wrap(read):
        @functools.wraps(read)
        def cached(path, *args, **kwargs):
            folder = os.environ.get("READ_CACHE_DIR")
            if not folder or not path or not Path(path).is_file():
                return read(path, *args, **kwargs)
            others = hashlib.sha1(repr((args, sorted(kwargs.items()))).encode()).hexdigest()[:12]
            kept = Path(folder) / f"{kind}-{file_fingerprint(path)[:20]}-{others}-{code_version()}.pickle"
            if kept.exists():
                try:
                    return pickle.loads(kept.read_bytes())
                except Exception:
                    pass  # unreadable: read the PDF again
            answer = read(path, *args, **kwargs)
            try:
                kept.parent.mkdir(parents=True, exist_ok=True)
                kept.write_bytes(pickle.dumps(answer))
            except Exception:
                pass
            return answer
        return cached
    return wrap
