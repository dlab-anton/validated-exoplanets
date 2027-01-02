"""Optional, serialized passage supply. Data only, never executes source files.

Set AUTOLAB_PASSAGES to a private shelf, AUTOLAB_SUPPLY to offline or online.
AUTOLAB_ORIGINALS is a path list of saved originals (SHA256, SHA256.ReadMe,
SHA256.txt for saved PDF layouts (without one the PDF is converted here), arXiv NUMBER.eprint, CDS J/.../ReadMe).
AUTOLAB_HISTORY is a path list of old bundle directories. For a retrospective
review only, AUTOLAB_SUPPLY_OBSTACLES=1 includes previous obstacles and new
open questions. Dates in supply.json are UTC. Only the planner writes.
"""
from collections import Counter
import contextlib
from datetime import datetime, timedelta, timezone
import fcntl
from functools import lru_cache
import hashlib
import html
import io
import json
import os
from pathlib import Path
import re
import subprocess
import tarfile
import tempfile
import time
from email.utils import parsedate_to_datetime
from urllib.error import HTTPError
from urllib.parse import quote
import zipfile

import archives
import code_files
import columns
import paper_parts
import passage_files as pf
import prior
import supply_borders
from supply_formats import Missing, Target, fold
import supply_formats as fmt
import zenodo_files as z


RECORD = re.compile(r"(?i)10\.5281/zenodo\.")


CDS = "https://cdsarc.cds.unistra.fr/"
PENDING = ("archive retry pending","archive backoff","the archive is closed for now")
# What no waiting and no better program of ours brings.
NOWHERE = re.compile(r"the archive does not give it|does not name the star|no open text and no abstract")


def later(e):
    """Whether the archive may still give it: it was silent, or is not to be asked now. What it refuses, and what stands nowhere, will not come by waiting."""
    if isinstance(e,Missing):
        return getattr(e,"later",False) or str(e) in (*PENDING,"no saved original (offline)")
    return not (isinstance(e,HTTPError) and 400 <= e.code < 500 and e.code not in (408,429)) and isinstance(e,OSError)


def paths(var):
    return [Path(x) for x in os.getenv(var, "").split(os.pathsep) if x]


def atomic(path, raw):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        f.write(raw)
    os.replace(f.name, path)


def save(path, obj):
    atomic(path, json.dumps(obj, ensure_ascii=False, sort_keys=True).encode())


def read(p):
    if p.is_symlink() or not p.is_file() or p.stat().st_size > z.MAX_BYTES:
        raise Missing("unsafe or oversized original", 1)
    return p.read_bytes()


def local(name, digest=None):
    if not z.safe(name):
        raise Missing("bad file name", 1)
    for root in paths("AUTOLAB_ORIGINALS"):
        p = root/name
        if p.is_file() and p.resolve().is_relative_to(root.resolve()):
            raw = read(p)
            if not digest or pf.digest(raw) == digest:
                return raw


def download(url):
    if not re.fullmatch(r"https://(?:zenodo\.org|raw\.githubusercontent\.com|arxiv\.org|"
                        r"api\.openalex\.org|cdsarc\.cds\.unistra\.fr|vizier\.idia\.ac\.za|exoplanetarchive\.ipac\.caltech\.edu)/[^\s#]+", url):
        raise Missing("not a public archive address", 1)
    data = archives.load(url, timeout=25)    # the one door to the network: its pauses, its second try, its look whether the answer is whole
    if not 0 < len(data) <= z.MAX_BYTES:
        raise Missing("empty or oversized download",1)
    return data


def retrieve(folder, url, version=""):
    """Under the shelf lock. Cache successes indefinitely and failures until retry."""
    sha = pf.digest((url+"\n"+version).encode())
    receipt = folder/(sha+".fetch")
    if not receipt.exists():
        for root in paths("AUTOLAB_ORIGINALS"):
            saved = root/receipt.name
            if saved.is_file():
                record = json.loads(read(saved))
                digest = record.get("sha256","")
                if record.get("url")==url and re.fullmatch("[0-9a-f]{64}",digest):
                    raw = read(root/digest)
                    if pf.digest(raw)==digest and (not version or version==digest):
                        return raw
    if receipt.exists():
        record = json.loads(read(receipt))
        if record.get("sha256"):
            data = read(folder/record["sha256"])
            if pf.digest(data) != record["sha256"] or version and pf.digest(data) != version:
                raise Missing("changed cache",1)
            return data
        if record.get("refused") and not url.startswith(CDS):    # Strasbourg says "not found" for every page while it is closed, so its word holds for a day only
            raise Missing(f"the archive does not give it (HTTP {record['refused']})",1)
        if record["retry"] > time.time():
            raise Missing("archive retry pending",1)
    if os.getenv("AUTOLAB_SUPPLY") != "online" or os.getenv("AUTOLAB_FROZEN"):
        raise Missing("no saved original (offline)",1)
    clock = folder/"next-fetch"
    if clock.exists():
        delay = float(clock.read_text())-time.time()
        if delay > 5:
            raise Missing("archive backoff",1)
        if delay > 0:
            time.sleep(delay)
    retry = time.time()+86400
    save(receipt, dict(url=url,retry=retry))
    try:
        data = download(url)
    except HTTPError as e:
        if e.code in (429,503):
            wait = (e.headers or {}).get("Retry-After","")
            if wait.isdecimal():
                retry = max(retry,time.time()+int(wait))
            elif wait:
                try:
                    retry = max(retry,parsedate_to_datetime(wait).timestamp())
                except (ValueError,TypeError,OverflowError):
                    pass
            save(receipt,dict(url=url,retry=retry))
            atomic(clock,str(retry).encode())
        elif url.startswith(CDS) and b"currently unavailable" in (e.read(z.MAX_PASSAGE) if e.fp else b""):
            raise Missing("the archive is closed for now",1) from e
        elif not later(e):
            save(receipt,dict(url=url,retry=retry,refused=e.code))
            raise Missing(f"the archive does not give it (HTTP {e.code})",1) from e
        raise
    finally:
        if not clock.exists() or float(clock.read_text()) < time.time():
            atomic(clock,str(time.time()+4).encode())
    digest = pf.digest(data)
    if version and version != digest:
        raise Missing("archive version mismatch",1)
    atomic(folder/digest,data)
    save(receipt,dict(url=url,sha256=digest))
    return data


def pinned(folder, key, address):
    sha = address.get("version") or address.get("sha256")
    if sha and not re.fullmatch("[a-f0-9]{64}",sha):
        raise Missing("invalid pin",1)
    for home in prior.shelves():
        try:
            raw = code_files.read(home,key.parts,z.MAX_BYTES)
        except FileNotFoundError:
            continue
        if sha and pf.digest(raw)!=sha:
            raise Missing("local version mismatch",1)
        return raw
    if sha:
        if (folder/sha).is_file():
            data = read(folder/sha)
            if pf.digest(data)==sha:
                return data
        raw = local(sha,sha)
        if raw is not None:
            return raw
    return retrieve(folder,key.url,sha or "")


def all_lines(url,raw):
    return url,raw,[(1,raw.count(b"\n")+1)]


def readable(url,raw):
    """A README without the lines that hold a mail address: a page with one is refused as a whole."""
    lines = raw.decode().split("\n")
    return url,raw,[(a,b) for a,b in fmt.spans(i for i,line in enumerate(lines,1) if not prior.EMAIL_RE.search(line))
                    if "".join(lines[a-1:b]).strip()]


def select(name, url, raw, target, tag="", docs=(), window=False):
    text = raw.decode("utf-8-sig")
    if "\x00" in text:
        raise Missing("binary original",1)
    ext = Path(name).suffix.lower()
    legend = "\n".join(d[1].decode() for d in docs)
    if ext in z.TABLES:
        cuts = fmt.delimited(text,target,{".tsv":"\t",".psv":"|"}.get(ext,","),tag,legend,name)
    elif ext == ".mrt" or ext == ".dat" and legend:
        cuts = fmt.fixed(text,target,legend,Path(name).name)
    elif ext == ".tex":
        cuts = fmt.tex(text,target)
    elif ext in z.OBJECTS:
        try:
            cuts = fmt.objects(text,target,ext!=".json")
        except ValueError:    # no single record with the star in a field of its own, or no valid JSON: the reader then gets the lines as they stand
            cuts = fmt.around(text,target,tag,"code" if ext==".json" else "lines")
    elif ext == ".xml":
        cuts = fmt.xml(text,target)
    elif window:
        cuts = fmt.prose(text,target,window)
    elif ext in (".html",".htm"):
        try:
            return [all_lines(url,fmt.page(text,target).encode()),*docs]
        except Missing:
            cuts = fmt.around(text,target,tag,"code")
    elif name.lower().endswith(".pdf"):
        cuts = fmt.around(text,target,tag,"pages")
    elif ext == ".dat":
        raise Missing("no description of the columns")
    else:
        prose = ext in (".md",".rst",".txt",".texi","")
        try:
            if not prose:
                raise Missing("unsupported source format",1)
            cuts = fmt.prose(text,target)
        except Missing:
            lines = text.split("\n")
            mail = {i for i,line in enumerate(lines,1) if prose and prior.EMAIL_RE.search(line)}
            # A hit is printed without mail addresses, so it is looked for in the text as it was printed. The lines that hold one are left out, as in readable.
            cuts = fmt.around("\n".join(prior.strip_emails(line) if i in mail else line for i,line in enumerate(lines,1)),target,tag,"text" if prose else "code")
            if mail:
                cuts = [(a,b) for a,b in fmt.spans(i for a,b in cuts for i in range(a,b+1) if i not in mail) if "".join(lines[a-1:b]).strip()]
    return [(url,raw,cuts),*docs]


def piece(name, url, raw, target, tag="", docs=()):
    """The certain record of the star in a file, else what the file says of it at the file's own borders."""
    if raw.startswith(b"%PDF-"):
        raw = z.pdf_text(raw)
    try:
        return on_a_page(select(name,url,raw,target,tag,docs))
    except (*z.ERRORS,OverflowError) as e:
        return borders(name,url,raw,target,tag,docs,e)


def on_a_page(material):
    """The material, if the shelf can hold it as one page."""
    lines = [line for _,raw,cuts in material for rows in [raw.decode().split("\n")] for a,b in cuts for line in rows[a-1:b]]
    if sum(len(x)+1 for x in lines)+250*sum(len(cuts) for _,_,cuts in material) > z.MAX_PASSAGE or any(map(prior.EMAIL_RE.search,lines)):
        raise Missing("surroundings larger than one page",1)
    return material


def borders(name, url, raw, target, tag, docs, e):
    """The second way, and the reason of the first where that fails too."""
    try:
        return supply_borders.part(name,url,raw,target,tag,docs,str(e) if isinstance(e,Missing) else "")
    except (*z.ERRORS,OverflowError,RecursionError) as other:
        raise other if isinstance(other,Missing) and not isinstance(e,Missing) else e


def readme(folder,key,raw,member,name,url):
    if Path(name).suffix.lower() not in z.TABLES | {".dat"}:
        return []
    if member and key.part.lower().endswith(".zip"):
        with zipfile.ZipFile(io.BytesIO(raw)) as arc:
            matches = [m for m in arc.namelist() if Path(m).parent in (Path("."),Path(member).parent)
                       and re.fullmatch(r"(?i)readme(?:\.(?:md|txt))?",Path(m).name)]
        if len(matches)==1:
            return [readable(key.url+"#"+matches[0],z.member_bytes(raw,key,matches[0]))]
    doc = local(pf.digest(raw)+".ReadMe")
    if doc:
        return [readable(url+"#ReadMe",doc)]
    if isinstance(key,code_files.Pin):
        for path in dict.fromkeys((str(Path(name).parent/"README.md"),"README.md")):
            side = key._replace(path=path)
            try:
                note = pinned(folder,side,{})
            except (OSError,Missing):
                continue
            if len(note)<z.MAX_PASSAGE and Path(name).name in note.decode():
                return [readable(side.url,note)]
    return []


def deposit_readme(folder,key):
    """The README that lies beside a file in its deposit, if it speaks of this file."""
    record,_,name = key.part.partition("/")
    found = set()
    for home in prior.shelves():
        with z.index(home) as db:
            if db is not None:
                found.update(db.execute("SELECT name,sha,url FROM part WHERE lower(name) IN (?,?,?)",
                                        [record+"/"+x for x in ("readme","readme.txt","readme.md")]))
    if not name:
        return []
    try:
        if not found:    # the index holds no file without an ending; the deposit itself says whether it has one
            listed = [f for f in json.loads(retrieve(folder,f"https://zenodo.org/api/records/{record}"))["files"]
                      if re.fullmatch(r"(?i)readme(?:\.(?:md|txt))?",f["key"]) and f["size"]<z.MAX_PASSAGE]
            if len(listed)!=1:
                return []
            side = z.Pin(record+"/"+listed[0]["key"],"")
            note = retrieve(folder,side.url)
            if "md5:"+hashlib.md5(note).hexdigest()!=listed[0]["checksum"]:
                return []
        elif len(found)!=1:
            return []
        else:
            part,sha,url = found.pop()
            side = z.pin(dict(source=z.SOURCE,id=part,part=part,version=sha,url=url))
            note = pinned(folder,side,dict(version=sha)) if side else b""
    except (OSError,Missing,KeyError,TypeError,json.JSONDecodeError):
        return []
    return [readable(side.url,note)] if name in note.decode() and len(note)<z.MAX_PASSAGE else []


def arxiv(folder, number, target):
    url = "https://arxiv.org/e-print/"+number
    data = local(number+".eprint") or retrieve(folder,url)
    files = []
    if data.lstrip().startswith(b"\\"):
        files.append(("source.tex",data))
    else:
        room = z.MAX_BYTES
        with tarfile.open(fileobj=io.BytesIO(data),mode="r|*") as archive:
            for entry in archive:
                room -= entry.size
                if room<0 or len(files)>500:
                    raise Missing("oversized e-print",1)
                name = entry.name.removeprefix("./")
                if (entry.isfile() and not entry.sparse and z.safe(name)
                        and Path(name).suffix.lower() in z.TABLES | {".tex",".mrt"}):
                    files.append((name,archive.extractfile(entry).read()))
    results = []
    for name,raw in files:
        try:
            results.append(select(name,url+"#"+name,raw,target))
        except (Missing,UnicodeError):
            continue
    if len(results)!=1:
        raise Missing("no unique source table")
    return results[0]


def on_arxiv(folder, name):
    """The number on arXiv of a paper that is known by its DOI: from our list of the papers about planets, else from the open places that OpenAlex knows.
    Where there is none, the abstract that is public, as material."""
    if re.fullmatch(r"\d{4}\.\d{4,5}",name):
        return name
    for home in prior.shelves():
        if (home/"arxiv.json").is_file():
            for w in json.loads((home/"arxiv.json").read_bytes()):
                if str(w.get("doi") or "").lower() == name.lower():
                    return w["id"]
    found = json.loads(retrieve(folder,"https://api.openalex.org/works/doi:"+quote(name)))
    number = prior.arxiv_of(*((x or {}).get("landing_page_url") for x in found.get("locations") or ()))
    if number:
        return number
    told = sorted((i,x) for x,at in (found.get("abstract_inverted_index") or {}).items() for i in at)
    said = dict(title=found.get("title"),doi=name,year=found.get("publication_year"),abstract=" ".join(x for _,x in told))
    if not told:
        raise Missing("no open text and no abstract: arXiv and OpenAlex know none",3)
    return all_lines("https://api.openalex.org/works/doi:"+name,("No open text of this work is known to arXiv or OpenAlex. Its public record:\n"
        +json.dumps(said,ensure_ascii=False,indent=1)).encode())


def paper(folder, name, target):
    """The whole printed pages that a piece of a paper was cut from, else those that name our star. A table is shown as it is printed, line by line."""
    number = on_arxiv(folder,name)
    if isinstance(number,tuple):
        return [number]
    if fmt.values_only(target.body):
        try:
            return arxiv(folder,number,target)
        except (*z.ERRORS,OverflowError):
            pass
    raw = retrieve(folder,"https://arxiv.org/pdf/"+number)
    if not raw.startswith(b"%PDF-"):
        raise Missing("the paper came not as a PDF",1)
    words = z.pdf_text(raw).decode("utf8","replace")
    pages = fmt.pages_of(words,target.body)
    ours = lambda page: target.named(page) or supply_borders.in_a_table(page,target)
    if not any(ours(words.split("\f")[n]) for n in pages):
        pages = [n for n,page in enumerate(words.split("\f")) if ours(page)]
        if not pages:
            raise Missing("the whole paper does not name the star",3)
    shown = words
    if fmt.values_only(target.body) or any(fmt.values_only(words.split("\f")[n]) for n in pages):
        shown = laid_out(raw)
    chosen = supply_borders.of_pages(shown,pages,target)
    if not chosen:
        shown = laid_out(raw)
        chosen = supply_borders.of_pages(shown,pages,target,rows_of_others=False)
    if not chosen:
        raise Missing("surroundings larger than one page",3)
    return [(f"https://arxiv.org/pdf/{number}#{number}.txt",shown.encode(),chosen)]


@lru_cache(maxsize=4)    # a star asks the same paper once for each of its hits, and turning a long one into text takes seconds
def laid_out(raw):
    """A PDF as it is printed, line by line. Wide gaps between columns are made narrow."""
    shown = subprocess.run(["pdftotext","-layout","-","-"],input=raw,capture_output=True,timeout=60,check=True).stdout.decode("utf8","replace")
    return "\n".join(re.sub(r"[^\S\n\f]{3,}","   ",x) for x in shown.split("\n"))


def indexed(a, target, bundle):
    sid, part = a["source"],a["part"]
    if not z.safe(part) or not re.fullmatch(r"(?:viz_\w+|git_\w+|papers_vizier|skydex_files|zenodo_files)",sid):
        raise Missing("unknown index",1)
    pins = [a] if a.get("version") and a.get("id") else [
        ad for h in bundle.get("hits",[]) for ad in h.get("addresses",[])
        if ad.get("source")==sid and ad.get("part")==part and ad.get("id") and ad.get("version")
        and (fold(target.body) in fold(h["excerpt"]) or
             fold(target.body.split("\n")[-1])==fold(h["excerpt"].split("\n")[-1].replace("|"," ")))]
    matches = set()
    for home in prior.shelves():
        with z.index(home,sid) as db:
            if db is None:
                continue
            for ad in pins:
                matches.update(db.execute("""SELECT p.url,r.head,r.text,r.place,p.sha FROM part p
                    JOIN row r ON p.id=r.part WHERE p.name=? AND p.sha=? AND r.place=? LIMIT 2""",
                    (part,ad["version"],ad["id"])))
    if len(matches)!=1:
        raise Missing("no unique pinned index row",1)
    link,head,line,place,sha = matches.pop()
    url = (link or a.get("url") or part)+"#"+place+"@"+sha
    if sid=="skydex_files" or (not head and re.search(r"@\d+$",place)
                                and Path(place.split("@")[0]).suffix.lower() in (".md",".txt",".rst")):
        return select(part,url,line.encode(),target,window=True)
    if not head or head[0] not in ",;\t|" or not z.row(head[1:],line,head[0]):
        raise Missing("no certain indexed header")
    return url,head,line


def pieces(a, name):
    """A file as far as our index holds it, from its pieces joined where they meet, and its address."""
    for home in prior.shelves():
        with z.index(home,a["source"]) as db:
            rows = db.execute("""SELECT r.place,r.text,p.url FROM part p JOIN row r ON p.id=r.part WHERE p.name=? AND p.sha=? AND substr(r.place,1,?)=?""",
                (a["part"],a["version"],len(name)+1,name+"@")).fetchall() if db else []
        joined, end = "", -1
        for at,text,url in sorted((int(x.rsplit("@",1)[1]),t,u) for x,t,u in rows if x.rsplit("@",1)[1].isdigit()):
            if at <= end and joined.endswith(text[:end-at]):
                joined += text[end-at:]
            elif at+len(text) > end:
                joined += fmt.GAP+text
            end = max(end,at+len(text))
        if joined:
            return joined,(rows[0][2] or a.get("url") or a["part"])+"#"+a["id"]+"@"+a["version"]
    raise Missing("no unique pinned index row",1)


def web_page(a, target, name):
    """The rows and paragraphs of a web page that a hit stands in."""
    joined,url = pieces(a,name)
    return [all_lines(url,fmt.page(joined,target).encode())]


def text_file(a, target, name):
    """The part of a plain text that a hit stands in: a printed table or log has no paragraph that names the star in words. Never over a gap."""
    joined,url = pieces(a,name)
    runs = [x for x in joined.split(fmt.GAP) if fold(target.body) in fold(x)]
    if len(runs)!=1:
        raise Missing("window lost or repeated",1)
    return [(url,runs[0].encode(),fmt.around(runs[0],target,"","text"))]


def json_record(a, target):
    """The whole record of our star in a JSON file of which the hit shows one branch: the largest branch around it that names our star and
    fits on a page, each part under its path. Copied from our index of the pinned file."""
    sid,part,place = a["source"],a["part"],a["id"]
    at = re.match(r"(.*\.json(?:l|5)?):(\..+)$",place,re.I)
    if not at:
        raise Missing("no certain indexed header")
    for home in prior.shelves():
        with z.index(home,sid) as db:
            rows = db.execute("""SELECT r.place,r.text,p.url FROM part p JOIN row r ON p.id=r.part WHERE p.name=? AND p.sha=? AND r.head='json'
                AND substr(r.place,1,?)=? ORDER BY r.id""",(part,a["version"],len(at[1])+1,at[1]+":")).fetchall() if db else []
        places = {x for x,_,_ in rows}
        of_star = target.named(re.sub("[_-]"," ",Path(at[1]).stem))    # a file under the star's own name speaks of it in every branch
        for n in sorted({i for i,c in enumerate(place+".") if c=="." and i>len(at[1])+(not of_star)}):    # from the outermost branch inwards
            top = place[:n]
            under = [(x,text) for x,text,_ in rows if x==top or x.startswith(top+".") or n==len(at[1])+1]
            shown = "\n".join(x[len(at[1])+1:]+": "+text for x,text in under if text!="{}")
            if (top in places or len(under)>1) and (of_star or target.named(shown)) and len(shown)<=z.MAX_PASSAGE-500 and not prior.EMAIL_RE.search(shown):
                whole = f"{at[1]}: the part of this file that holds what it says of this star, each piece with its path\n"+shown
                return [all_lines((rows[0][2] or a.get("url") or part)+"#"+top+"@"+a["version"],whole.encode())]
    raise Missing("no certain indexed header")


def index_page(a,target,bundle):
    try:
        evidence = indexed(a,target,bundle)
    except Missing:
        if not a.get("version") or not a.get("id"):
            raise
        if (at := re.match(r"(.*\.html?)@\d+$",a["id"],re.I)):
            return web_page(a,target,at[1])
        if (at := re.match(r"(.*\.(?:txt|md|rst))@\d+$",a["id"],re.I)):
            return text_file(a,target,at[1])
        return json_record(a,target)
    if isinstance(evidence,list):
        return evidence
    address,head,line = evidence
    table = head[1:]+"\n"+line
    cuts = fmt.delimited(table,target,head[0])
    return [(address,table.encode(),cuts)]


def at_commit(a):
    """The address of one file at one commit, whose bytes the index has written down."""
    m = re.fullmatch(r"https://github\.com/([\w.-]+)/([\w.-]+)/blob/([0-9a-f]{7,40})/([^?#]+)",a.get("url") or "")
    if m and z.safe(a.get("part","")) and m[4]==quote(a["part"]) and re.fullmatch("[0-9a-f]{64}",a.get("version") or ""):
        return f"https://raw.githubusercontent.com/{m[1]}/{m[2]}/{m[3]}/{m[4]}"


def copy_legend(folder, part):
    """What the columns of a table mean, in the words of the catalogue, from the copy of VizieR in South Africa: its answer carries title and columns above the rows."""
    url = "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source="+quote(part.removesuffix(".tsv"),safe="/+")+"&-out.max=1&-out.all"
    raw = retrieve(folder,url)
    lines = raw.decode().split("\n")
    told = [i for i,line in enumerate(lines,1) if re.match(r"#(?:Name|Title|Column)\b",line)]
    if not any(lines[i-1].startswith("#Column") for i in told) or f"#Name: {part.removesuffix('.tsv')}" not in [line.rstrip() for line in lines]:
        raise Missing("no legend in the copy")
    return url,raw,fmt.spans(told)


def legend_of(folder,part):
    """What the columns of a table of VizieR mean: the ReadMe of its catalogue, the words of its paper that we hold, or the copy in South Africa."""
    if not re.fullmatch(r"J/(?:[\w.+-]+/){3}[\w.+-]+",part) or not z.safe(part):
        raise Missing("unrecognized CDS path",1)
    base = part.rsplit("/",1)[0]
    url = "https://cdsarc.cds.unistra.fr/ftp/"+base+"/"
    docs = []
    raw = local(base+"/ReadMe")
    if raw:
        if not any(Path(part).stem == Path(name).stem for name in columns.parse_vizier_readme(raw.decode())):
            raise Missing("ReadMe describes another table")
        docs.append(all_lines(url+"ReadMe",raw))
    for note in columns.load_paper_notes():
        if part not in note["tables"] or not str(note["line"]).isdigit():
            continue
        src = local(note["source_file"],note["sha256"])
        n = int(note["line"])
        if src and note["quote"] in src.decode().split("\n")[n-1]:
            docs.append((note["source_file"],src,[(n,n)]))
    if not docs:
        try:
            doc = retrieve(folder,url+"ReadMe")
            if not any(Path(part).stem == Path(name).stem for name in columns.parse_vizier_readme(doc.decode())):
                raise Missing("ReadMe describes another table")
            docs.append(all_lines(url+"ReadMe",doc))
        except (Missing,OSError) as e:
            try:
                docs.append(copy_legend(folder,part))
            except (Missing,OSError):
                other = Missing("CDS legend unavailable")
                other.later = later(e)
                raise other from e
    return docs


def catalogue(folder,a,target,bundle):
    part = a["part"]
    docs = legend_of(folder,part)
    base = part.rsplit("/",1)[0]
    url = "https://cdsarc.cds.unistra.fr/ftp/"+base+"/"
    try:
        address,head,line = indexed(a,target,bundle)
    except Missing:
        name = Path(part).stem+".dat"
        data = local(base+"/"+name) or retrieve(folder,url+name)
        return select(name,url+name,data,target,docs=docs)
    raw = (head[1:]+"\n"+line).encode()
    cuts = fmt.delimited(raw.decode(),target,head[0],legend="\n".join(d[1].decode() for d in docs))
    return [(address,raw,cuts),*docs]


def original(folder, a, target, bundle):
    source = a["source"]
    if source=="code" and (key:=code_files.pin(a)):
        raw = pinned(folder,key,a)
        if not raw:
            raise Missing("empty archive file",1)
        docs = readme(folder,key,raw,"",key.path,key.url)
        return piece(key.path,key.url,raw,target,docs=docs)
    if source=="code":
        raise Missing("GitHub commit not pinned",1)
    if source==z.SOURCE and (key:=z.pin(a)):
        name,member,tag = z.location(key,a["id"])
        url = key.url+"#"+name
        try:
            raw = pinned(folder,key,a)
        except (Missing,OSError) as e:
            try:
                return index_page(a,target,bundle)
            except Missing as other:
                other.later = later(e)
                raise
        data = z.member_bytes(raw,key,member)
        if name.lower().endswith(".pdf"):
            layout = local(pf.digest(data)+".txt")
            if layout:
                data = layout
                name += ".txt"
            else:
                data = z.pdf_text(data)    # the text that the index was made of, so the hit stands in it
        if tag.startswith("@unread"):    # our index read only the caption of this table
            target.body,tag = re.sub(r"(?s)^table not read, look at the paper: ","",target.body.strip()),""
        docs = readme(folder,key,raw,member,name,url)
        try:
            return on_a_page(select(name,url,data,target,tag,docs))
        except (*z.ERRORS,OverflowError) as e:
            own = docs
            docs = [] if member or docs or not isinstance(e,Missing) else deposit_readme(folder,key)
            if docs:
                try:
                    if Path(name).suffix.lower()==".txt":
                        return [(url,data,fmt.own_line(data.decode("utf-8-sig"),target,tag)),*docs]
                    return on_a_page(select(name,url,data,target,tag,docs))
                except (*z.ERRORS,OverflowError):
                    pass
            return borders(name,url,data,target,tag,own or docs,e)
    if source==z.SOURCE:
        raise Missing("deposit not pinned",1)
    if source=="skydex_files" or source.startswith("git_"):
        try:
            return index_page(a,target,bundle)
        except Missing:
            url = at_commit(a)    # the list keeps only the newest edition of a page, and the hit speaks of an older one
            if not url:
                raise
            tag = re.search(r"(?:@|:)\d+$",a.get("id") or "")
            return piece(a["part"],url,retrieve(folder,url,a["version"]),target,tag[0] if tag else "")
    if source.startswith("viz_") or source=="papers_vizier":
        return catalogue(folder,a,target,bundle)
    if source in ("paper","papers_arxiv") and (name := paper_parts.work(dict(addresses=[a]))) and not RECORD.match(name):
        return paper(folder,name,target)
    sha = a.get("version","")
    if re.fullmatch("[a-f0-9]{64}",sha) and z.safe(a.get("part","")):
        raw = local(sha,sha)
        url = a.get("url") or a["part"]
        if not raw and url.startswith("https://exoplanetarchive.ipac.caltech.edu/") and "?" not in url:
            raw = retrieve(folder,url,sha)
        if raw:
            return piece(a["part"],url,raw,target,docs=readme(folder,None,raw,"",a["part"],url))
    raise Missing("no versioned original",1)


def install(folder, star, hit, material, restore=False):
    """material is (address, original UTF8 bytes, 1-based inclusive ranges)."""
    key = hit['hash']
    if not str(star.get("tic","")).isdecimal():
        raise ValueError('invalid host')
    if not hit.get('addresses') or prior.hit_hash(hit['excerpt']) != key:
        raise ValueError('not the cited hit')
    if restore:
        hit = {k:hit[k] for k in ('hash','title','year','sources','kind','addresses','excerpt') if k in hit}
    else:
        hit = {k:hit[k] for k in ('hash','addresses','excerpt')}
    cuts = []
    for url, raw, spans in material:
        if not raw or len(raw)>z.MAX_BYTES or re.search(r"[\x00-\x1f]",url):
            raise ValueError("invalid source")
        sha = pf.digest(raw)
        p = folder / sha
        if not p.exists():
            atomic(p,raw)
        cuts.append(dict(url=url, sha256=sha, lines=spans))
    text = pf.extract(folder, cuts)
    if not text:
        raise ValueError('empty page')
    receipt = dict(tic=str(star['tic']), hit=hit, cuts=cuts, page=pf.digest(text.encode()), restore=restore)
    name = folder / (str(star['tic'])+'-'+key+'.json')
    data = json.dumps(receipt, ensure_ascii=False, sort_keys=True).encode()
    if len(data)>500000:
        raise ValueError('oversized source receipt')
    if name.exists() and data != name.read_bytes():
        raise ValueError('conflicting source receipt')
    atomic(name,data)
    return text


def historical(doc, key):
    """Replay the two stored renderings, reject ambiguous addresses or edited text."""
    matches = []
    for v in doc.get('hits', []):
        for row in (v, dict(v, data=None)):
            text = prior.strip_emails(prior.format_hit_excerpt(row, v.get('source_name','')).strip())
            if prior.hit_hash(text) == key:
                h = dict(hash=key, sources=[v['source']], title=v.get('title',''), year='',
                         kind='table' if row.get('data') else 'prose',
                         addresses=[prior._hit_address(v, v['source'])], excerpt=text)
                if h not in matches:
                    matches.append(h)
    if len(matches) == 1:
        return matches[0]



def recover(bundle, record_dir, key):
    slug = bundle["slug"]
    if not re.fullmatch(r"[\w-]+",slug):
        raise Missing("invalid slug",2)
    tic = str(bundle["star"]["tic"])
    matches = []
    for folder in paths("AUTOLAB_HISTORY"):
        path = folder/(slug+".json")
        if not path.is_file():
            continue
        doc = json.loads(read(path))
        old = doc.get("bundle",doc)
        if old.get("slug")==slug and str(old["star"]["tic"])==tic:
            matches.extend(h for h in old["hits"] if h.get("hash")==key and
                           prior.hit_hash(h.get("excerpt",""))==key and h.get("addresses"))
    if not matches and record_dir:
        path = Path(record_dir)/"prior.json"
        if path.is_file():
            doc = json.loads(read(path))
            if str(doc.get("star",{}).get("tic"))==tic and (h:=historical(doc,key)):
                matches.append(h)
    if not matches or any(m["addresses"]!=matches[0]["addresses"] for m in matches):
        raise Missing("missing or ambiguous cited hit",2)
    return matches[0]


def same_row(hit, bundle):
    """The hit of the newest search that prints the same row of the very same file (one sha256) in another way."""
    def rows(h):
        return {(a.get("source"),a["id"],a["version"]) for a in h.get("addresses") or () if a.get("id") and
                re.search(r":\d+$",a["id"]) and re.fullmatch("[a-f0-9]{64}",a.get("version") or "")}
    same = [h for h in bundle["hits"] if h["hash"] != hit["hash"] and rows(h) & rows(hit)]
    return same[0] if len(same) == 1 else None


def headed_row(hit, bundle):
    """The hit of the newest search that prints the same row of the same file under the names of its columns, where this one came without them.
    An old list kept neither line nor edition, so every value of the row has to stand there in the same order; empty cells do not count. A row of
    VizieR is left to catalogue, which brings the description of its columns along."""
    parts = lambda h: {(a.get("source"),a["part"]) for a in h.get("addresses") or () if a.get("part") and not a["source"].startswith(("viz_","papers_vizier"))}
    values = hit["excerpt"].strip().split("\n")[-1].replace("|"," ").split()
    same = [h for h in bundle["hits"] if h["hash"] != hit["hash"] and h["excerpt"].startswith("Table: ") and parts(h) & parts(hit)
            and len(lines := h["excerpt"].strip().split("\n")) > 2 and "|" in lines[-2] and lines[-1].replace("|"," ").split() == values]
    return same[0] if len(values) > 3 and len(same) == 1 else None


def whole_record(hit, bundle):
    """(address, text) of the whole description of the Zenodo record, where this hit is a window of it (N/record.md) and the same search has it in full."""
    at = {m[1] for a in hit.get("addresses") or () for m in [re.fullmatch(r"(\d+)/record\.md(?:@\d+)?",a.get("id") or "")] if m}
    window = " ".join(hit["excerpt"].split("\n",1)[-1].split()).strip(". …")
    if len(at) != 1 or len(window) < 80:
        return None
    number = at.pop()
    names = re.compile(r"(?:zenodo\.|zenodo\.org/records?/|^)"+number+"$")
    whole = [h["excerpt"] for h in bundle["hits"] if h["hash"] != hit["hash"] and z.SOURCE not in h["sources"] and len(h["excerpt"]) <= z.MAX_PASSAGE
             and any(names.search(str(a.get(k) or "")) for a in h.get("addresses") or () for k in ("id","part","url"))
             and window in " ".join(h["excerpt"].split()) and not re.search(r"(?:…|\.{3})\s*$",h["excerpt"])]
    return ("https://zenodo.org/records/"+number,min(whole,key=lambda x:(len(x),x))) if whole else None


def description(folder, hit):
    """The whole public description of a Zenodo record, where this hit is a window of it (N/record.md) and no list of ours has it in full."""
    at = {m[1] for a in hit.get("addresses") or () for m in [re.fullmatch(r"(\d+)/record\.md(?:@\d+)?",a.get("id") or "")] if m}
    if len(at) != 1:
        return None
    url = "https://zenodo.org/api/records/"+at.pop()
    told = json.loads(retrieve(folder,url))["metadata"]
    plain = lambda text: " ".join(html.unescape(re.sub(r"<[^>]*>"," ",html.unescape(text))).split())
    text = told["title"]+"\n"+"\n".join(filter(None,map(plain,re.split(r"(?i)</(?:p|li|h\d|tr|div)>|<br\s*/?>",told.get("description") or ""))))
    words = [w for w in re.findall(r"\w{4,}",plain(hit["excerpt"].split("\n",1)[-1]))[1:-1]]
    if not words or sum(w in text for w in words) < .9*len(words):
        raise Missing("archive version mismatch",1)
    return all_lines(url+"#metadata.description",prior.strip_emails(text).encode())


def closed_record(folder, hit):
    """What Zenodo makes public of a paper that was not fetched and whose files it gives to nobody: the description, and that the files are closed. None where there are files to read."""
    numbers = {m[1] for a in hit.get("addresses") or () if a.get("source")=="paper" for m in [re.fullmatch(r"10\.5281/zenodo\.(\d+)",a.get("id") or "")] if m}
    if len(numbers) != 1 or "[not fetched" not in hit["excerpt"]:
        return None
    url = "https://zenodo.org/api/records/"+numbers.pop()
    record = json.loads(retrieve(folder,url))
    told = record["metadata"]
    if url.rsplit("/",1)[1] != str(record["id"]) or record.get("files") or told.get("access_right") not in ("restricted","closed","embargoed"):
        return None
    said = {k:told[k] for k in ("title","publication_date","version","access_right","resource_type","related_identifiers","relations") if told.get(k)}
    said["description"] = " ".join(html.unescape(re.sub(r"<[^>]+>"," ",told.get("description") or "")).split())
    return all_lines(url+"#metadata",json.dumps(said,ensure_ascii=False,indent=1).encode())


def supply(folder,bundle,f,by_hash,record_dir):
    star,key = bundle["star"],f["hash"]
    if not pf.location(star,key):
        raise Missing("invalid host or hit",2)
    restore = key not in by_hash
    hit = recover(bundle,record_dir,key) if restore else by_hash[key]
    if prior.hit_hash(hit["excerpt"]) != key:
        raise Missing("changed excerpt",2)
    if restore and (row := same_row(hit,bundle)):
        at = row["addresses"][0]
        docs = legend_of(folder,at["part"]) if at["source"].startswith(("viz_","papers_vizier")) and at["part"].startswith("J/") else []    # a row of VizieR without the words for its columns only raises the next question
        install(folder,star,hit,[all_lines(at.get("url") or "search#"+row["hash"],row["excerpt"].encode()),*docs],True)
        return
    target = Target(star,f["signal"],hit)
    failures = []
    for address in hit.get("addresses",[]):
        try:
            material = original(folder,address,target,bundle)
            install(folder,star,hit,material,restore)
            return
        except Missing as e:
            failures.append(e)
        except (*z.ERRORS, OverflowError) as e:
            failures.append(Missing(type(e).__name__,1 if isinstance(e,OSError) else 3))
            failures[-1].later = later(e)
    if row := headed_row(hit,bundle):
        install(folder,star,hit,[all_lines(row["addresses"][0].get("url") or "search#"+row["hash"],row["excerpt"].encode())],restore)
        return
    if row := whole_record(hit,bundle):
        install(folder,star,hit,[all_lines(row[0],row[1].encode())],restore)
        return
    try:
        if row := closed_record(folder,hit) or description(folder,hit):
            install(folder,star,hit,[row],restore)
            return
    except Missing as e:
        failures.append(e)
    except z.ERRORS as e:
        failures.append(Missing(type(e).__name__,1))
    catalogues = {"surveys","exofop_toi","nea_k2","nea_toi"}
    if (restore and hit.get("sources") and set(hit["sources"]) <= catalogues
            and hit.get("kind")=="prose" and target.mentions(hit["excerpt"])
            and not re.search(r"\.{3}|…|not fetched|\||\t",hit["excerpt"])):
        material = [all_lines("saved-reading#"+key,hit["excerpt"].encode())]
        install(folder,star,hit,material,True)
        return
    worst = max(failures,key=lambda e:e.cause,default=Missing("no original address",1))
    worst.later = any(map(later,failures))
    raise worst


def program():
    """The program that looks for passages. A wait that an older one wrote down is looked at once more (card 396)."""
    here = Path(__file__).resolve().parent
    return pf.digest(b"".join((here/x).read_bytes() for x in ("supply_pages.py","supply_formats.py","supply_borders.py","passage_files.py")))[:16]


def fill(bundle, findings, by_hash, record_dir):
    """Queue each unresolved finding once. A receipt is the last write for a page."""
    folder = Path(os.environ["AUTOLAB_PASSAGES"])
    folder.mkdir(mode=0o700,parents=True,exist_ok=True)
    ledger = folder/"supply.json"
    changed = False
    waiting = json.loads(read(ledger))["waiting"] if ledger.exists() else {}
    tomorrow = (datetime.now(timezone.utc)+timedelta(days=1)).date().isoformat()
    there, news = set(), {}
    with (folder/"supply.lock").open("a") as lock:
        for f in findings:
            ref = "/".join((bundle["slug"],f["signal"],f["key"]))
            if f.get("passage_id"):
                continue
            # One text at a time under the lock: a star with a hundred of them (each fetch keeps its pause) let all other stars wait for minutes.
            fcntl.flock(lock,fcntl.LOCK_EX)
            path = pf.location(bundle["star"],f["hash"])
            try:
                if not path or not path.exists():
                    supply(folder,bundle,f,by_hash,record_dir)
                elif f["hash"] in by_hash and not pf.page(bundle["star"],by_hash[f["hash"]],prior.hit_hash):
                    raise Missing("receipt for different edition",1)
                changed = True
                there.add(ref)
                news.pop(ref,None)
            except (*z.ERRORS, OverflowError) as e:
                was = news.get(ref) or waiting.get(ref) or {}
                if was.get("program") != program():
                    was = {}
                asked = str(e) not in PENDING and (not was or was.get("retry","") < tomorrow)    # once a day, and only where the archive was asked
                news[ref] = dict(later=later(e),tries=was.get("tries",0)+asked,hash=f["hash"],cause=getattr(e,"cause",1),
                                 reason=str(e) if isinstance(e,Missing) else type(e).__name__,retry=tomorrow,program=program())
                there.discard(ref)
            finally:
                fcntl.flock(lock,fcntl.LOCK_UN)
        fcntl.flock(lock,fcntl.LOCK_EX)    # the ledger belongs to all stars: what others wrote meanwhile stays
        waiting = {k:v for k,v in (json.loads(read(ledger))["waiting"] if ledger.exists() else {}).items() if k not in there} | news
        save(ledger,dict(waiting=waiting,counts=Counter(v["cause"] for v in waiting.values())))
    return changed


def untried(bundle, findings):
    """Whether fill would look for a passage that nobody, or only an older program, has looked for yet. Reads only."""
    ledger = Path(os.environ["AUTOLAB_PASSAGES"])/"supply.json"
    waiting = json.loads(read(ledger))["waiting"] if ledger.exists() else {}
    now, today = program(), datetime.now(timezone.utc).date().isoformat()
    hits = {h["hash"]: h for h in bundle.get("hits") or ()}
    past = [waiting.get("/".join((bundle["slug"],f["signal"],f["key"]))) or {} for f in findings if not f.get("passage_id")
            and not (f["hash"] in hits and pf.page(bundle["star"],hits[f["hash"]],prior.hit_hash))]    # its page is there, and the judges decided without it
    return any(w.get("program")!=now or comes(w) and w["retry"]<=today for w in past)


def comes(entry):
    """Whether it is worth waiting for this text: the archive was silent, and that only once. Silent on a second day as well, it counts as not to be had."""
    return bool(entry.get("later")) and entry.get("tries",1) < 2


def looked_for(bundle, findings):
    """{finding: what came of the search for its whole text}, as the ledger of this shelf has it from this program."""
    ledger = Path(os.environ["AUTOLAB_PASSAGES"])/"supply.json"
    waiting, now = json.loads(read(ledger))["waiting"] if ledger.exists() else {}, program()
    found = {f["key"]: waiting.get("/".join((bundle["slug"],f["signal"],f["key"]))) or {} for f in findings}
    return {k:w for k,w in found.items() if w.get("program")==now}


def nowhere(entry):
    """Whether the text was looked for in every free way and is not to be had."""
    return bool(NOWHERE.search(entry.get("reason") or "")) or bool(entry.get("later")) and not comes(entry)


def ways(hit):
    """The public places where the whole text of a hit is looked for."""
    sources = {str(a.get("source") or "") for a in hit.get("addresses") or ()}
    return ", ".join(filter(None,(
        "arXiv and the open places that OpenAlex knows" if sources & {"paper","papers_arxiv"} else "",
        "the deposit on Zenodo" if z.SOURCE in sources or any(RECORD.match(str(a.get("id") or "")) for a in hit.get("addresses") or ()) else "",
        "the repository on GitHub" if any(x=="code" or x.startswith("git_") for x in sources) else "",
        "our own copies"))) 

def fill_due(bundle, cuts, by_hash, during_fill=contextlib.nullcontext):
    """Like untried(), but filter each hit separately before one locked fill."""
    past = looked_for(bundle, cuts)
    today = datetime.now(timezone.utc).date().isoformat()
    due = [f for f in cuts if not (w := past.get(f["key"])) or comes(w) and w["retry"] <= today]
    if due:
        with during_fill():
            fill(bundle, due, by_hash, None)


def still_waiting(bundle, findings, automatic):
    """Delivery and decoding are separate. Retain waits after a second plan."""
    folder = Path(os.environ["AUTOLAB_PASSAGES"])
    if not folder.is_dir():
        return
    ledger = folder/"supply.json"
    with (folder/"supply.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        waiting = json.loads(read(ledger))["waiting"] if ledger.exists() else {}
        for f in findings:
            reason = automatic.get(f["key"],{}).get("reason")
            ref = "/".join((bundle["slug"],f["signal"],f["key"]))
            if reason and ref not in waiting:
                waiting[ref] = dict(hash=f["hash"], cause=2 if "missing from bundle" in reason else 3,
                                    reason=reason,retry=(datetime.now(timezone.utc)+timedelta(days=1)).date().isoformat(),program=program())
        save(ledger,dict(waiting=waiting,counts=Counter(v["cause"] for v in waiting.values())))
