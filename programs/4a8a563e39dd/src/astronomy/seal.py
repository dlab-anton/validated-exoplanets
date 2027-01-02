"""Keep command entry off the moving line and name each input to a verdict."""
from contextlib import contextmanager
from contextvars import ContextVar
import hashlib
from pathlib import Path

LINE = Path("/mnt/storage/autolab/line")


def off_line():
    if Path(__file__).resolve().parents[2] == LINE.resolve():
        raise SystemExit("Run this tool with tools/run --commit FULL_ID TOOL instead of running on the shared line.")


_active = ContextVar("verdict_inputs", default=None)


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


@contextmanager
def inputs(folder):
    """One verdict, including all its signals. Keep private paths out of the result."""
    files, hashes = {}, {}
    token = _active.set((folder, files, hashes))
    try:
        yield hashes
        for name, path in files.items():
            if digest(path) != hashes[name]:
                raise ValueError(f"cannot judge: {name} changed")
    finally:
        _active.reset(token)


def using(path, name=None):
    """Explicitly name a data input at its reader. Outside a verdict just return it."""
    active = _active.get()
    if active is not None:
        folder, files, hashes = active
        name = name or path.relative_to(folder).as_posix()
        if name not in files:
            hashes[name] = digest(path)
            files[name] = path
        elif files[name] != path:
            raise ValueError(f"cannot judge: two sources for {name}")
    return path
