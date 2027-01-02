"""What does the paper say about each source, and where is that source? For the judges who compare the two.

Writes claims.txt, every sentence that cites something, those with an equation,
table, section or number first, and sources/KEY.txt, the text of each cited paper
that is open. A PDF loses exponents and fractions, so the authors' own LaTeX
follows the printed text where arXiv has it. What is on arXiv is often the version
before review, so the published one follows too, wherever an open copy exists. Texts are kept in the ignored .local/sources, because most
papers cite the same ones. It judges nothing. Runs on the host, where the network is.
"""
import argparse
import datetime
import gzip
import hashlib
from difflib import SequenceMatcher
import io
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import time
import unicodedata
import urllib.error
import urllib.parse

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need
import archives

CACHE = HERE.parent.parent/".local/sources"
CITE = re.compile(r"\\cite[a-z]*\*?((?:\[[^\]]*\])*)\{([^}]+)\}")
EXACT = re.compile(r"(?:Eqs?\.|Tables?|Secs?\.|Sections?|Figs?\.|Figure|App\.)[~\s(]*[0-9A-Z]|\$[^$]*[0-9]")
NEAR = 90    # characters after a citation that may still speak of it
PAUSE = 3    # seconds between requests, as arXiv asks
TYPED = "===== THE SAME PAPER AS ITS AUTHORS TYPED IT, IN LATEX ====="
JOURNAL = "===== THE SAME PAPER AS THE JOURNAL PUBLISHED IT ====="
CLOSED = "No open copy found. Numbers of tables, equations and authors, and even values, can differ from the text above."
BESIDE = "===== PUBLISHED BESIDE THE PAPER BY ITS AUTHOR, WHO ASKS THAT THE PAPER BE CITED FOR IT ====="
ONLINE = {"10.1088/0067-0049/208/1/9": "https://www.pas.rochester.edu/~emamajek/EEM_dwarf_UBVIJHK_colors_Teff.txt"}    # read by a person first
OPEN = {"10.1117/12.2233418": "https://heasarc.gsfc.nasa.gov/docs/tess/docs/jenkinsSPIE2016-copyright.pdf"}    # copies at an official place, found and read by a person
SCANS = {"apj": "ApJ", "the astrophysical journal": "ApJ", "apjs": "ApJS", "aj": "AJ", "the astronomical journal": "AJ", "aap": "A&A", "astronomy and astrophysics": "A&A", "astronomy and astrophysics supplement series": "A&AS",
         "mnras": "MNRAS", "pasp": "PASP", "ap ss": "Ap&SS"}
READ = "Text of a scan, read by a machine. A digit, a sign or an exponent can be wrong, so look at the page itself before you call one false."
DATA = ("10.17909", "10.26134", "10.26131", "10.26133", "10.5270")    # MAST, ExoFOP, the archives. They say which data was used and state nothing
AROUND = 700    # characters of the paragraph before a sentence that are shown with it, half as many after it
TABLES = "===== FILES PUBLISHED WITH IT ====="
PICTURE = "ONLY PICTURES OF THE PAGES. No program can search them. Open this file and read the page:"
ABSTRACT = "ONLY THE ABSTRACT. No open copy of the paper was found. What is not said here may still be in the paper."
MOST = 80_000_000    # bytes of an unpacked archive. It is read in memory and never unpacked to disk


def plain(text):
    text = "".join(c for c in unicodedata.normalize("NFKD", re.sub(r"\\[a-zA-Z]+|[{}$\\]", "", text)) if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", text.casefold()).strip()


def entries(bib):
    out = {}
    for m in re.finditer(r"@\w+\{([^,\s]+),(.*?)\n\}", bib, re.S):
        fields = {k.lower(): v for k, v in re.findall(r"\n\s*(\w+)\s*=\s*\{(.*?)\},?\s*(?=\n|$)", m[2]+"\n", re.S)}
        # A publisher's DOI can hold something that looks like an arXiv number, such as 2010.17242.
        said = re.sub(r"(?i)10\.(?!48550/arxiv)[0-9]{4,9}/[^\s}]+", " ", " ".join(fields.get(k, "") for k in ("eprint", "url", "note", "journal", "doi")))
        number = next((x[1] for x in [re.search(r"(?<![0-9])([0-9]{4}\.[0-9]{4,5}(?![0-9])|[a-z-]+/[0-9]{7}(?![0-9]))", said)] if x), None)
        out[m[1]] = dict(title=re.sub(r"[{}]", "", fields.get("title", "")), author=fields.get("author", ""), doi=fields.get("doi"), arxiv=number, **{k: fields.get(k, "") for k in ("journal", "volume", "pages", "year")})
    return out


def claims(tex, every=False):
    """One row per citing sentence or table row: its keys, whether it says something exact, the text, and what stands
    before and after it in its paragraph. With every, the sentences that cite nothing too."""
    text = re.sub(r"(?<!\\)%.*", "", tex).split("\\begin{document}")[-1]
    paragraphs = [re.sub(r"\s+", " ", x).strip() for x in re.split(r"\n[ \t]*\n", text)]
    text = re.sub(r"\s+", " ", text)
    # Not after an abbreviation, so "Eq. 4" stays with its sentence.
    cuts = [0, *(m.end() for m in re.finditer(r"(?<!Eq)(?<!Eqs)(?<!Sec)(?<!Secs)(?<!Fig)(?<!Figs)(?<!al)(?<!e\.g)(?<!i\.e)[.;](?=\s+[\\A-Z(])|\\\\|\\item", text)), len(text)]
    rows = []
    for a, b in zip(cuts, cuts[1:]):
        said = text[a:b].strip()
        found = CITE.findall(said)
        if found or every and said:
            home = next((x for x in paragraphs if said in x), said)
            before, after = home.split(said, 1)
            keys = list(dict.fromkeys(k.strip() for _, ks in found for k in ks.split(",")))
            near = [m[1]+" "+said[m.end():m.end()+NEAR].split("\\cite")[0] for m in CITE.finditer(said)]
            rows.append(dict(keys=keys, exact=any(EXACT.search(x) for x in near), text=said, before=before[-AROUND:].strip(), after=after[:AROUND//2].strip()))
    return rows


def get(url):
    return archives.load(url)


def find(entry, fetch):
    """The arXiv number, from the reference itself or from a search whose title really matches."""
    if entry["arxiv"]:
        return entry["arxiv"]
    title = plain(entry["title"])
    words = sorted({w for w in title.split() if w.isalpha() and len(w) > 4}, key=lambda w: (-len(w), w))[:2]
    if len(words) < 2:
        return None
    who = plain(entry["author"].split(" and ")[0].split(",")[0]).split()
    ask = " AND ".join([f"ti:{w}" for w in words]+[f"au:{w}" for w in who[-1:]])
    raw = fetch("https://export.arxiv.org/api/query?max_results=10&search_query="+urllib.parse.quote(ask)).decode(errors="replace")
    time.sleep(PAUSE)
    for m in re.finditer(r"<entry>(.*?)</entry>", raw, re.S):
        found, number = re.search(r"<title>(.*?)</title>", m[1], re.S), re.search(r"<id>[^<]*/abs/([^<]+?)(?:v[0-9]+)?</id>", m[1])
        if found and number and SequenceMatcher(None, plain(found[1]), title).ratio() > .75:
            return number[1]
    return None


def text_of(pdf):
    return subprocess.run(["pdftotext", "-", "-"], input=pdf, capture_output=True, timeout=120, check=True).stdout


def typed(raw):
    """The LaTeX of a paper. What its authors commented out was never published, so it is left out."""
    if raw[:2] == b"\x1f\x8b":
        with gzip.open(io.BytesIO(raw)) as f:
            raw = f.read(MOST+1)
    if len(raw) > MOST or raw[:5] == b"%PDF-":
        return ""
    try:
        with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as t:
            files = {m.name.removeprefix("./"): t.extractfile(m).read().decode(errors="replace") for m in t if m.isfile() and m.name.lower().endswith(".tex")}
    except tarfile.TarError:
        files = {"": raw.decode(errors="replace")}
    # A paper in several files is put together in the order it is printed in. Equations are counted later.
    used, out = set(), []

    def whole(text, depth=0):
        def put(m):
            name = next((n for n in (m[1].strip(), m[1].strip()+".tex") if n.removeprefix("./") in files), "").removeprefix("./")
            if not name or depth > 5:
                return m[0]
            used.add(name)
            return "\n"+whole(files[name], depth+1).split("\\end{document}")[0]+"\n"
        return re.sub(r"(?m)(?<!%)\\(?:input|include)\s*\{([^{}]+)\}", put, re.sub(r"(?m)^\s*%.*$", "", text))
    order = sorted(files, key=lambda n: ("\\documentclass" not in files[n] and "\\documentstyle" not in files[n], n))
    first = [(n, whole(files[n])) for n in order]
    for text in [t for n, t in first if n not in used]:
        text = re.sub(r"\\begin\{comment\}.*?\\end\{comment\}|\\iffalse\b.*?\\fi\b", "", text.replace("\r\n", "\n").replace("\r", "\n"), flags=re.S).split("\\end{document}")[0]
        out += [x for x in (re.sub(r"(?<!\\)((?:\\\\)*)%.*", r"\1", line) if "%" in line else line for line in text.split("\n")) if x.strip()]
    text = "\n".join(out)
    return text if "\\" in text and sum(c == "\ufffd" for c in text) < len(text)/50 else ""


def with_latex(kept, fetch):
    """Add the LaTeX once. A paper without any gets a line that says so."""
    text = kept.read_bytes()
    number = re.match(rb"arXiv ([0-9A-Za-z./-]+)\n", text)
    if TYPED.encode() in text or not number:
        return
    try:
        url = "https://arxiv.org/e-print/"+number[1].decode()
        raw = fetch(url)
        latex = typed(raw)
        save(kept, "latex.pdf" if raw[:5] == b"%PDF-" else "latex.tar.gz", raw, url)
    except urllib.error.HTTPError as exc:
        if exc.code not in (403, 404):
            return    # try again next time
        latex = ""
    except (OSError, EOFError):
        return
    finally:
        time.sleep(PAUSE)
    part = kept.with_suffix(".part")
    part.write_bytes(text.rstrip()+f"\n\n{TYPED}\n{latex or 'Not available. An exponent that seems to be missing above proves nothing.'}\n".encode())
    part.replace(kept)


def save(kept, name, raw, url, **more):
    """The file exactly as it came, with its fingerprint and where it came from."""
    folder = CACHE/"files"/kept.stem
    folder.mkdir(parents=True, exist_ok=True)
    (folder/name).write_bytes(raw)
    index = folder/"origin.json"
    known = json.loads(index.read_text()) if index.is_file() else {}
    known[name] = dict(url=url, sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw), day=datetime.date.today().isoformat(), **more)
    index.write_text(json.dumps(known, indent=1)+"\n")


def right(text, entry):
    """Is this the paper the reference names? Its first page has to carry nearly every word of the title."""
    first, words = plain(text[:9000].decode(errors="replace")).replace(" ", ""), {w for w in plain(entry["title"]).split() if len(w) > 3}
    return bool(words) and sum(w in first for w in words) >= .8*len(words)


def published(entry, fetch, read, kept):
    """The journal's own version from any open place that hands it out. A place that refuses is left alone."""
    doi = (entry["doi"] or "").strip()
    if not doi or doi.lower().startswith(("10.48550", "10.17909", "10.5281", "10.26134", "10.26133")):
        return b""
    try:
        work = json.loads(fetch("https://api.openalex.org/works/doi:"+urllib.parse.quote(doi)))
    except urllib.error.HTTPError as exc:
        if exc.code != 404:
            raise
        return b""
    except ValueError:
        return b""
    finally:
        time.sleep(PAUSE/3)
    pmc = str((work.get("ids") or {}).get("pmcid") or "").rstrip("/").rsplit("/", 1)[-1]
    urls = [f"https://www.ebi.ac.uk/europepmc/webservices/rest/PMC{pmc.removeprefix('PMC')}/fullTextXML"] if pmc else []
    pages = []
    for place in (work.get("locations") or []):
        if place.get("version") == "publishedVersion" and place.get("is_oa"):
            urls += [place["pdf_url"]] if place.get("pdf_url") else []
            pages += [place["landing_page_url"]] if place.get("landing_page_url") and not place.get("pdf_url") else []
    seen = set()
    for url in (urls+pages)[:7]:
        if url in seen or not url.startswith("https://"):
            continue
        seen.add(url)
        try:
            raw, came = fetch(url), url
            named = re.search(rb'citation_pdf_url"\s+content="(https://[^"]+)"', raw[:3_000_000]) if raw[:5] != b"%PDF-" else None
            if named:
                came = named[1].decode()
                raw = fetch(came)
            if raw[:5] == b"%PDF-":
                text = read(raw)
            elif b"<article" in raw[:3000] and url.endswith("fullTextXML"):
                text = re.sub(rb"[ \t]*\n\s*", b"\n", re.sub(rb"<[^>]+>", b" ", re.sub(rb"</(?:p|title|tr|caption|label|sec|table-wrap|disp-formula)>", b"\n", raw)))
            else:
                continue
        except (OSError, ValueError, subprocess.SubprocessError):
            continue    # it refused or is down. The next place may have it
        finally:
            time.sleep(PAUSE/3)
        if len(text) > 5000 and right(text, entry):
            save(kept, "journal.pdf" if raw[:5] == b"%PDF-" else "journal.xml", raw, came)
            return text
    return b""


def scanned(entry, fetch, read, kept):
    """An old paper from the scans that the ADS keeps open for everyone."""
    journal = SCANS.get(plain(entry["journal"].replace("\\", " ")) or plain(entry["journal"].lstrip("\\")))
    page, year = re.match(r"\s*([A-Z]?)([0-9]+)", entry["pages"]), entry["year"].strip()
    who = plain(entry["author"])[:1].upper()
    if not (journal and page and who and re.fullmatch(r"[0-9]{4}", year) and int(year) < 2002 and entry["volume"].strip().isdigit()):
        return b""
    code = year+journal.ljust(5, ".")+entry["volume"].strip().rjust(4, ".")+(page[1] or ".")+page[2].rjust(4, ".")+who
    url = "https://articles.adsabs.harvard.edu/pdf/"+urllib.parse.quote(code)
    try:
        raw = fetch(url)
        text = read(raw) if raw[:5] == b"%PDF-" else b""
    except (OSError, subprocess.SubprocessError):
        return b""
    finally:
        time.sleep(PAUSE)
    if len(raw) > 50_000 and not plain(text.decode(errors="replace").replace(code, "")):
        save(kept, "scan.pdf", raw, url)     # year, journal, volume, page and author name this paper and no other
        return f"{PICTURE}\n{CACHE/'files'/kept.stem/'scan.pdf'}\n\n{entry['title']}\n".encode()
    if len(text) < 2000 or not right(text, entry):
        return b""
    save(kept, "scan.pdf", raw, url)
    return READ.encode()+b"\n\n"+text


def zenodo(entry, fetch, read, kept):
    """A preprint on Zenodo with the tables beside it, so that a claim that something is not listed can be checked."""
    number = re.fullmatch(r"(?i)10\.5281/zenodo\.([0-9]+)", (entry["doi"] or "").strip())
    if not number:
        return b""
    try:
        record = json.loads(fetch("https://zenodo.org/api/records/"+number[1]))
        files = [(f["key"], int(f["size"]), f["links"]["self"]) for f in record["files"]]
    except (OSError, ValueError, KeyError, TypeError):
        return b""
    text, beside, room = b"", b"", 6_000_000
    for name, size, url in sorted(files, key=lambda f: (not f[0].lower().endswith(".pdf"), f[1])):
        paper = name.lower().endswith(".pdf")
        if not url.startswith("https://zenodo.org/api/") or "/" in name or paper and text or not paper and (not name.lower().endswith((".csv", ".txt", ".md", ".tex")) or size > room) or size > 40_000_000:
            continue
        try:
            raw = fetch(url)
            time.sleep(PAUSE/3)
            if paper:
                found = read(raw)
                if len(found) > 5000 and right(found, entry):
                    text = found
                    save(kept, "journal.pdf", raw, url)
            else:
                room -= len(raw)
                save(kept, "beside_"+name, raw, url)
                beside += f"\n\n--- {name} ---\n".encode()+raw
        except (OSError, subprocess.SubprocessError):
            continue
    return text+(f"\n\n{TABLES}\n".encode()+beside if beside else b"") if text else b""


def by_hand(entry, fetch, read, kept):
    url = OPEN.get((entry["doi"] or "").casefold())
    try:
        raw = fetch(url) if url else b""
        text = read(raw) if raw[:5] == b"%PDF-" else b""
    except (OSError, subprocess.SubprocessError):
        return b""
    if len(text) < 5000 or not right(text, entry):
        return b""
    save(kept, "author.pdf", raw, url)
    return text


def abstract(entry, fetch):
    """What the index says the paper is about. Better than nothing, and marked as no more than that."""
    try:
        work = json.loads(fetch("https://api.openalex.org/works/doi:"+urllib.parse.quote(entry["doi"] or "")))
    except (OSError, ValueError):
        return b""
    placed = sorted((i, w) for w, at in (work.get("abstract_inverted_index") or {}).items() for i in at)
    text = " ".join(w for _, w in placed)
    same = SequenceMatcher(None, plain(work.get("title") or ""), plain(entry["title"])).ratio() > .75
    return f"{ABSTRACT}\n\n{work['title']}\n\n{text}\n".encode() if same and len(text) > 200 else b""


def with_journal(kept, entry, fetch, read):
    text = kept.read_bytes()
    if JOURNAL.encode() in text or text.startswith(b"journal "):
        return
    try:
        found = published(entry, fetch, read, kept)
    except OSError:
        return    # the index is down. Try again next time
    part = kept.with_suffix(".part")
    part.write_bytes(text.rstrip()+f"\n\n{JOURNAL}\n".encode()+(found.rstrip() or CLOSED.encode())+b"\n")
    part.replace(kept)


def limits(text):
    """What a kept text cannot prove: an abstract lacks most of the paper, and in a scan single characters are wrong."""
    return "abstract" if ABSTRACT in text[:600] else "pictures" if PICTURE in text[:600] else "scan" if READ in text[:600] else ""


def with_table(kept, doi, fetch):
    """Some authors keep a table online that is newer than the paper. Without it a fair citation looks false."""
    url, text = ONLINE.get(doi.casefold()), kept.read_bytes()
    if not url or BESIDE.encode() in text:
        return
    try:
        table = fetch(url)
        save(kept, "beside.txt", table, url)
    except OSError:
        return    # try again next time
    part = kept.with_suffix(".part")
    part.write_bytes(text.rstrip()+f"\n\n{BESIDE}\n{url}\n".encode()+table)
    part.replace(kept)


def source(key, entry, fetch, read):
    """The cached text, or a fresh copy. A paper that is not open is remembered as such for this run only."""
    CACHE.mkdir(parents=True, exist_ok=True)
    kept = CACHE/(re.sub(r"[^A-Za-z0-9]+", "_", entry["doi"] or key).lower()+".txt")
    if kept.is_file() and not (limits(kept.read_text(errors="replace")) == "abstract" and time.time()-kept.stat().st_mtime > 60*86400):
        with_latex(kept, fetch)
        with_journal(kept, entry, fetch, read)
        with_table(kept, entry["doi"] or "", fetch)
        return kept, dict(abstract="abstract only", pictures="pictures only").get(limits(kept.read_text(errors="replace")), "kept")
    if (entry["doi"] or "").startswith(DATA):
        return None, "a data set"
    number, state = find(entry, fetch), "no open text"
    if number:
        pdf = fetch("https://arxiv.org/pdf/"+number)
        text = read(pdf)
        time.sleep(PAUSE)
        if not right(text, entry):    # the number may belong to another paper
            number, state = None, f"arXiv {number} does not carry this title"
    if not number:
        text = zenodo(entry, fetch, read, kept) or published(entry, fetch, read, kept) or by_hand(entry, fetch, read, kept) or scanned(entry, fetch, read, kept)
        if not text:
            text = abstract(entry, fetch) if entry["doi"] else b""
            if not text:
                return None, state
            state = "abstract only"
        part = kept.with_suffix(".part")
        part.write_bytes(f"journal {entry['doi']}\n\n".encode()+text)
        part.replace(kept)
        with_table(kept, entry["doi"] or "", fetch)
        return kept, dict(abstract="abstract only", pictures="pictures only").get(limits(kept.read_text(errors="replace")), "journal")
    save(kept, "arxiv.pdf", pdf, "https://arxiv.org/pdf/"+number)
    part = kept.with_suffix(".part")
    part.write_bytes(f"arXiv {number}\n\n".encode()+text)
    part.replace(kept)
    with_latex(kept, fetch)
    with_journal(kept, entry, fetch, read)
    with_table(kept, entry["doi"] or "", fetch)
    return kept, "arXiv "+number


def rebuild(kept, read=text_of):
    """Make the LaTeX part of a kept text again from the saved file, if this program reads it better now than then.
    Only when the printed text proves that both files are the same version."""
    have, text = CACHE/"files"/kept.stem, kept.read_text(errors="replace")
    if TYPED not in text or not (have/"latex.tar.gz").is_file() or not (have/"arxiv.pdf").is_file():
        return False
    printed, rest = text.split(TYPED, 1)
    flat = lambda t: " ".join(t.split())
    latex = typed((have/"latex.tar.gz").read_bytes())
    if not latex or flat(latex) in flat(rest) or flat(read((have/"arxiv.pdf").read_bytes()).decode(errors="replace")) not in flat(printed):
        return False
    after = min((i for i in (rest.find("\n"+mark) for mark in (JOURNAL, BESIDE)) if i >= 0), default=len(rest))
    part = kept.with_suffix(".part")
    part.write_text(f"{printed}{TYPED}\n{latex}\n{rest[after:]}")
    part.replace(kept)
    index = have/"origin.json"
    known = json.loads(index.read_text())
    known["latex.tar.gz"]["same_text"] = True
    index.write_text(json.dumps(known, indent=1)+"\n")
    return True


def originals(entries_, fetch=get, read=text_of, say=print):
    """Fetch the original files of texts that were kept before their files were. Changes no text.
    A file that is no longer the one the text was made from is kept too, and marked."""
    for key, entry in entries_.items():
        kept = CACHE/(re.sub(r"[^A-Za-z0-9]+", "_", entry["doi"] or key).lower()+".txt")
        have = CACHE/"files"/kept.stem
        number = re.match(r"arXiv (\S+)\n", kept.read_text(errors="replace")[:80]) if kept.is_file() else None
        if not kept.is_file() or (have/"origin.json").is_file():
            continue
        got = []
        for name, url in (("arxiv.pdf", "https://arxiv.org/pdf/"), ("latex.tar.gz", "https://arxiv.org/e-print/")) if number else ():
            try:
                raw = fetch(url+number[1])
                text = " ".join((read(raw) if name == "arxiv.pdf" else typed(raw).encode()).decode(errors="replace").split())
                same = bool(text) and text in " ".join(kept.read_text(errors="replace").split())
                save(kept, "latex.pdf" if name != "arxiv.pdf" and raw[:5] == b"%PDF-" else name, raw, url+number[1], **({"same_text": same} if text else {}))
                got.append(name+("" if same or not text else " (NOT the version the text is from)"))
            except (OSError, EOFError, subprocess.SubprocessError) as exc:
                say(f"  {key} {name}: {exc}")
            time.sleep(PAUSE)
        if JOURNAL in kept.read_text(errors="replace") and CLOSED not in kept.read_text(errors="replace") or not number:
            try:
                found = published(entry, fetch, read, kept)
                if found:
                    index = have/"origin.json"
                    known = json.loads(index.read_text())
                    same = " ".join(found.decode(errors="replace").split()) in " ".join(kept.read_text(errors="replace").split())
                    next(v for k, v in known.items() if k.startswith("journal."))["same_text"] = same
                    index.write_text(json.dumps(known, indent=1)+"\n")
                    got.append("journal"+("" if same else " (NOT the version the text is from)"))
            except OSError as exc:
                say(f"  {key} journal: {exc}")
        say(key, "·", ", ".join(got) or "nothing came", "· its LaTeX text was made again" if got and rebuild(kept, read) else "")


def run(bundle, out, fetch=get, read=text_of, say=print):
    bundle, out = Path(bundle), Path(out)
    tex, = bundle.glob("*.tex")
    known, rows = entries((bundle/"references.bib").read_text()), claims(tex.read_text())
    need(rows and known, "no citations found in this bundle")
    (out/"sources").mkdir(parents=True, exist_ok=True)
    cited, state = list(dict.fromkeys(k for r in rows for k in r["keys"])), {}
    for k in cited:
        if k not in known:
            state[k] = "not in references.bib"
            continue
        try:
            kept, state[k] = source(k, known[k], fetch, read)
        except (OSError, subprocess.SubprocessError) as exc:
            kept, state[k] = None, "failed, try again: "+type(exc).__name__
        if kept:
            shutil.copyfile(kept, out/"sources"/f"{k}.txt")
            state[k] = "sources/"+k+".txt"+(", "+state[k] if state[k].endswith("only") else "")
        elif say and state[k] != "a data set":
            say(k, "·", state[k])
    rows.sort(key=lambda r: not r["exact"])
    with open(out/"claims.txt", "w") as f:
        print(len(rows), "citing sentences, those with an equation, table, section or number first.\n", file=f)
        for n, r in enumerate(rows, 1):
            print(f'{n}. {"EXACT" if r["exact"] else "general"} · '+"; ".join(f"{k}: {state[k]}" for k in r["keys"])+"\n   "+r["text"][:900]+"\n", file=f)
    (out/"sources.json").write_text(json.dumps(state, indent=1))
    return dict(claims=len(rows), exact=sum(r["exact"] for r in rows), cited=len(cited), texts=sum(s.startswith("sources/") for s in state.values()))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("bundle")
    ap.add_argument("folder", nargs="?", help="where to write claims.txt and sources/")
    ap.add_argument("--originals", action="store_true", help="only fetch the original files of texts kept earlier")
    args = ap.parse_args()
    try:
        if args.originals:
            originals(entries((Path(args.bundle)/"references.bib").read_text()))
            return 0
        need(args.folder, "say where to write")
        r = run(args.bundle, args.folder)
    except (ValueError, OSError) as exc:
        print("HOLD", exc)
        return 2
    print(f'{r["claims"]} citing sentences, {r["exact"]} of them exact, in {args.folder}/claims.txt. Text of {r["texts"]} of {r["cited"]} cited sources in {args.folder}/sources.')
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
