"""A negative answer needs evidence. A failed read is never negative."""
import csv
import hashlib
import json
import re
from dataclasses import dataclass
from datetime import date, datetime, timezone
from pathlib import Path
import seal


@dataclass(frozen=True, eq=False)
class Answer:
    state: str
    value: object

    def __post_init__(self):
        v = self.value
        if self.state == "NOTHING":
            if not isinstance(v, list) or not v:
                raise ValueError("NOTHING needs dated sources")
            for s in v:
                if not isinstance(s, dict) or not str(s.get("id") or "").strip() or not re.fullmatch(
                        "[0-9a-f]{64}", str(s.get("sha256"))):
                    raise ValueError("missing source or SHA-256")
                date.fromisoformat(str(s.get("at"))[:10])
        elif self.state == "UNKNOWN":
            if not isinstance(v, str) or not v.strip():
                raise ValueError("UNKNOWN needs a reason")
        elif self.state != "FOUND" or v is None or v in ("", [], {}):
            raise ValueError("expected FOUND with a result")

    def __bool__(self):
        raise TypeError("inspect answer.state explicitly")

    __len__ = __bool__

    def __eq__(self, other):
        if other is None:
            raise TypeError("inspect answer.state explicitly")
        return isinstance(other, Answer) and (self.state, self.value) == (other.state, other.value)

    def json(self):
        return {"state": self.state, "value": self.value}

    def write(self, path):
        Path(path).write_text(json.dumps(self.json(), allow_nan=False) + "\n")

    def require(self):
        if self.state == "UNKNOWN":
            raise ValueError(self.value)
        return self

    @classmethod
    def read(cls, path):
        return read(path, lambda p: cls(**json.loads(p.read_text())))


def FOUND(what):
    return Answer("FOUND", what)


def NOTHING(asked):
    return Answer("NOTHING", asked)


def UNKNOWN(why):
    return Answer("UNKNOWN", why)


def missing(name, reason):
    return UNKNOWN(f"cannot judge: {name} is missing ({reason})")


def required_object(path):
    result = read(path)
    if result.state != "FOUND" or not isinstance(result.value, dict):
        missing(path.name, path).require()
    return result.value


def read(path, parse=lambda p: FOUND(json.loads(p.read_text())), *, name=None):
    p = Path(path)
    try:
        if not p.is_file() or not p.stat().st_size:
            return UNKNOWN(f"{p}: missing or empty")
        result = parse(seal.using(p, name))
        if not isinstance(result, Answer):
            return UNKNOWN(f"{p}: invalid answer")
        return result
    except (OSError, ValueError, TypeError, KeyError, csv.Error) as exc:
        return UNKNOWN(f"{p}: {exc}")


def source(path):
    p = Path(path)
    if not p.is_file() or not p.stat().st_size:
        raise ValueError(f"{p}: missing or empty")
    with p.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    return dict(id=p.name, at=datetime.fromtimestamp(p.stat().st_mtime, timezone.utc).date().isoformat(),
                sha256=digest)
