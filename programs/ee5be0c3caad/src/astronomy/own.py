"""What belongs to the person who uses this program and not to the program: the name on the papers, the place of the findings, the Pythons and the keys of this computer.

It stands in ~/.config/autolab/settings.json (or in the file that AUTOLAB_SETTINGS names) and never in the repository. tools/setup writes it. No key stands in it, only the name of the file that holds keys."""
import json
import os
from pathlib import Path
import sys

NOBODY = "Name of the author"
FIELDS = {"name": "the name on the papers", "orcid": "the ORCID of that person", "affiliation": "where that person works", "findings": "the address of the repository for the findings",
          "findings_folder": "the folder of that repository on this computer", "github": "the name of that person on GitHub", "own_words": "comma-separated words that stand on that person's own pages and nowhere else (titles, names of batches)",
          "own_accounts": "comma-separated account names of that person; somebody else's page may cite them", "licence": "the licence of the findings, if not CC-BY-4.0",
          "ai_systems": "which AI systems were used and for which steps (no model version numbers)",
          "askully_checks": "comma-separated Askully check keys confirmed by the person (ran_code, known_answers, worked_steps, other_ai, searched_known, not_checked)",
          "checked_by_author": "plain sentence(s) stating what the person checked in person (never made up)",
          "askully_footer": "yes or no: include the Askully (v3) logo and footer on every page of generated PDFs (default yes)",
          "zenodo_token": "a file with the key for drafts on Zenodo", "zenodo_publish_token": "a file with the key that publishes them",
          "publish_planets": "yes: tools/findings publish may push every planet that is ready. Without it nothing leaves this computer", "publish_batches": "yes: a frozen batch may go to Zenodo and Skydex. Without it nothing does",
          "python_measure": "a Python with NumPy, SciPy and Astropy", "python_fpp": "a Python with TRICERATOPS", "keys": "a file with lines like OPENALEX_API_KEY=...",
          "reader_command": "shell command for the split-reading helper (default: agy as in readers.py; set to 'none' to disable)"}


def place():
    return Path(os.environ.get("AUTOLAB_SETTINGS") or Path.home()/".config/autolab/settings.json")


def settings():
    p = place()
    return json.loads(p.read_text()) if p.is_file() else {}


def author():
    """The person whose papers these are. Without settings the paper says that a name is missing, and nobody else's stands there."""
    s = settings()
    return dict(name=s.get("name") or NOBODY, orcid=s.get("orcid") or "0000-0000-0000-0000", affiliation=s.get("affiliation") or "Independent Researcher")


def may(switch):
    """Has the person said yes to this, once and for all, with tools/setup? Everything else is a no."""
    return settings().get(switch) == "yes"


def mail():
    """The address that stands in a commit: that of GitHub which reaches nobody, never one of the person."""
    name = str(settings().get("github") or "").strip()
    if not name:    # an invented name is the account of a stranger
        raise ValueError("cannot commit: the setting github is missing")
    return f"{name}@users.noreply.github.com"


def workers(default=6, given=None):
    """Number of worker processes: --workers if given, else AUTOLAB_WORKERS, else default (at least 1)."""
    raw = given if given is not None else os.environ.get("AUTOLAB_WORKERS")
    if raw is not None and str(raw).strip():
        try:
            return max(1, int(raw))
        except ValueError:
            pass
    return max(1, int(default))


if __name__ == "__main__":    # for the starters in tools/: own.py FIELD prints it, or nothing
    print(settings().get(sys.argv[1]) or "" if len(sys.argv) == 2 and sys.argv[1] in FIELDS else "")
