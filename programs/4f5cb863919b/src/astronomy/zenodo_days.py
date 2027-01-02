"""Incremental public file history. Run with the zenodo_files shelf and output DB."""
import argparse
from collections import defaultdict
from datetime import datetime, timezone
import gzip
import hashlib
import io
import zipfile
import json
from pathlib import Path
import re
import sqlite3
import time
import urllib.parse

import archives
import listing_dates

API = 'https://zenodo.org/api/records'
LIMIT = 200_000_000
SCHEMA = """
CREATE TABLE IF NOT EXISTS replies(id INTEGER PRIMARY KEY, url, fetched, server_date, status, sha256);
CREATE TABLE IF NOT EXISTS records(record TEXT PRIMARY KEY, concept, version INTEGER, created, publication_date, reply, UNIQUE(concept,version));
CREATE TABLE IF NOT EXISTS files(record, concept, version INTEGER, created, file, checksum, first_created, size INTEGER, first_public, PRIMARY KEY(record,file));
CREATE INDEX IF NOT EXISTS history ON files(concept,file,version);
CREATE TABLE IF NOT EXISTS shelf(record TEXT PRIMARY KEY, signature);
CREATE TABLE IF NOT EXISTS downloads(checksum PRIMARY KEY, reply, parsed INTEGER);
CREATE TABLE IF NOT EXISTS pc(checksum, star, period REAL, epoch REAL, duration REAL, line INTEGER);
CREATE INDEX IF NOT EXISTS pc_star ON pc(star);
CREATE TABLE IF NOT EXISTS shelf_read(checksum PRIMARY KEY);
CREATE TABLE IF NOT EXISTS words(id INTEGER PRIMARY KEY, word TEXT UNIQUE);
CREATE TABLE IF NOT EXISTS seen(file INTEGER, star INTEGER, period REAL, PRIMARY KEY(file,star,period)) WITHOUT ROWID;
CREATE VIEW IF NOT EXISTS signals AS SELECT f.word AS checksum, s.word AS star, period FROM words f JOIN seen ON seen.file=f.id JOIN words s ON s.id=seen.star;
CREATE TRIGGER IF NOT EXISTS new_signal INSTEAD OF INSERT ON signals BEGIN
  INSERT OR IGNORE INTO words(word) VALUES(new.checksum),(new.star);
  INSERT OR IGNORE INTO seen SELECT f.id, s.id, new.period FROM words f, words s WHERE f.word=new.checksum AND s.word=new.star AND new.period IS NOT NULL;
END;
"""


def opened(out):
    """The history. Its signals were a table that wrote the checksum and the name of the star twice for every period, ten times the size of today's."""
    db = sqlite3.connect(out.resolve().as_uri(),uri=True)
    if old := db.execute("SELECT 1 FROM sqlite_master WHERE name='signals' AND type='table'").fetchone():
        db.executescript("DROP INDEX IF EXISTS by_star; ALTER TABLE signals RENAME TO signals_before")
    db.executescript(SCHEMA)
    if old or db.execute("SELECT 1 FROM sqlite_master WHERE name='signals_before'").fetchone():
        with db:
            db.execute("INSERT OR IGNORE INTO words(word) SELECT DISTINCT checksum FROM signals_before UNION SELECT DISTINCT star FROM signals_before")
            db.execute("""INSERT OR IGNORE INTO seen SELECT f.id, s.id, period FROM signals_before b JOIN words f ON f.word=b.checksum JOIN words s ON s.word=b.star
                WHERE period IS NOT NULL ORDER BY 1,2,3""")
            db.execute("DROP TABLE signals_before")
        db.execute("VACUUM")
    return db


class Client:
    def __init__(self, db):
        self.db = db

    def fetch(self, url, limit=LIMIT):
        """One address through the only door to the network, which keeps the pauses, tries again and looks whether the answer is whole."""
        for patience in (3, 2, 1, 0):
            try:
                raw = archives.load(url, timeout=300, unsaved=True)
                break
            except OSError as exc:    # after one silence the door stays shut for a while, and every later question of this run would fail unasked
                wait = re.search(r"retry in (\d+) ?s", str(exc))
                if not wait or not patience or int(wait[1]) > 300:
                    raise
                time.sleep(int(wait[1])+1)
        if len(raw) > limit:
            raise ValueError('oversize')
        cur = self.db.execute('INSERT INTO replies(url,fetched,status,sha256) VALUES(?,?,?,?)',
                              (url, datetime.now(timezone.utc).isoformat(), 200, hashlib.sha256(raw).hexdigest()))
        self.db.commit()
        return raw, cur.lastrowid

    def pages(self, url):
        items = {}
        page = 1
        while True:
            raw, ref = self.fetch(url + ('&' if '?' in url else '?') + f'size=25&page={page}')
            data = json.loads(raw)['hits']
            total = data['total']
            if isinstance(total,dict):
                total = total['value']
            before = len(items)
            for rec in data['hits']:
                items[str(rec['id'])] = rec,ref
            if len(items) == total:
                return items
            if len(items) == before:
                raise ValueError('incomplete page')
            page += 1


def version(rec):
    return int(rec['metadata']['relations']['version'][0]['index'])+1


def save(db, items):
    by_concept = defaultdict(list)
    for rec, ref in items.values():
        by_concept[str(rec['conceptrecid'])].append((rec,ref))
    for cid, group in by_concept.items():
        history = defaultdict(list)
        ordered = sorted(group,key=lambda x:version(x[0]))
        if len({version(x[0]) for x in ordered}) != len(group):
            continue
        with db:
            # A partial reply must not evict previously known versions.
            old = {r[0] for r in db.execute("SELECT record FROM records WHERE concept=?",(cid,))}
            if old - {str(r["id"]) for r,_ in ordered}:
                continue
            db.execute('DELETE FROM files WHERE concept=?',(cid,))
            db.execute('DELETE FROM records WHERE concept=?',(cid,))
            for rec, ref in ordered:
                rid = str(rec['id'])
                v = version(rec)
                created = rec['created']
                pub = rec['metadata'].get('publication_date') or ''
                db.execute('INSERT INTO records VALUES(?,?,?,?,?,?)',(rid,cid,v,created,pub,ref))
                for f in rec.get('files',[]):
                    key = f['key'], f['checksum']
                    hist = history[key]
                    hist.append((created,max(created[:10],pub[:10])))
                    db.execute('INSERT INTO files VALUES(?,?,?,?,?,?,?,?,?)',
                               (rid,cid,v,created,*key,hist[0][0],f['size'],hist[0][1]))


def update(folder, out):
    import fixed_tables
    db = opened(out)
    client = Client(db)
    parts = defaultdict(dict)
    with sqlite3.connect(f'file:{folder}/index.sqlite?mode=ro&immutable=1',uri=True) as src:
        fixed_tables.persist(db, fixed_tables.parts_of(src))
        for name,mark in src.execute('SELECT name,mark FROM part'):
            rid, key = name.split('/',1)
            parts[rid][key] = mark
    concepts = folder/'concepts.json'
    mapping = json.loads(concepts.read_text())['records'] if concepts.exists() else {}
    known = dict(db.execute('SELECT * FROM shelf'))
    todo = {r:json.dumps(p,sort_keys=True) for r,p in parts.items() if known.get(r)!=json.dumps(p,sort_keys=True)}
    print('indexed',len(parts),'new or changed',len(todo),flush=True)
    for field in ('conceptrecid','id'):
        ids = sorted({mapping[r] if r in mapping else r for r in todo if (r in mapping)==(field=='conceptrecid')})
        for i in range(0,len(ids),25):
            chunk = ids[i:i+25]
            url = API+'?'+urllib.parse.urlencode(dict(q=field+':('+' OR '.join(chunk)+')',all_versions='true'))
            try:
                items = client.pages(url)
                if field=='conceptrecid':
                    save(db,items)
                else:
                    # Newly indexed records may not have a local concept mapping yet.
                    ids_to_expand = sorted({str(x[0]["conceptrecid"]) for x in items.values()})
                    if ids_to_expand:
                        query = "conceptrecid:("+" OR ".join(ids_to_expand)+")"
                        all_versions = client.pages(API+"?"+urllib.parse.urlencode(dict(q=query,all_versions="true")))
                        save(db,all_versions)
                        items = all_versions
                for r in list(todo):
                    if mapping.get(r,r) in chunk and r in items and db.execute('SELECT 1 FROM records WHERE record=?',(r,)).fetchone():
                        with db:
                            db.execute('INSERT OR REPLACE INTO shelf VALUES(?,?)',(r,todo.pop(r)))
                print(field,i,len(items),'left',len(todo),flush=True)
            except (OSError,ValueError,KeyError) as exc:
                print('batch',i,str(exc)[:150],flush=True)
    for r in list(todo):
        try:
            items = client.pages(f'{API}/{r}/versions')
            save(db,items)
            if r in items and db.execute('SELECT 1 FROM records WHERE record=?',(r,)).fetchone():
                with db:
                    db.execute('INSERT OR REPLACE INTO shelf VALUES(?,?)',(r,todo.pop(r)))
            else:
                print('unresolved',r,flush=True)
        except (OSError,ValueError,KeyError) as exc:
            print(r,str(exc)[:150],flush=True)
    for part, mark, size in fixed_tables.readmes(db, parts):
        if db.execute("SELECT 1 FROM byte_layout WHERE sha=?", (mark,)).fetchone():
            continue
        try:
            raw, _ = client.fetch(f"{API}/{part.replace('/', '/files/', 1)}/content", size)
            if len(raw) != size or "md5:"+hashlib.md5(raw).hexdigest() != mark:
                raise ValueError("checksum mismatch")
            with db:
                db.execute("INSERT OR IGNORE INTO byte_layout VALUES (?,?)",
                           (mark, fixed_tables.descriptions(raw) or "[]"))
        except (OSError, ValueError) as exc:
            print("unresolved ReadMe", part, str(exc)[:100], flush=True)
    print('unresolved',len(todo),flush=True)
    db.close()



def index_rows(db, checksum, path, pc=False):
    """Only an understood, complete table can prove a row absent."""
    import gzip
    if zipfile.is_zipfile(path):
        # Read data members in memory only. Non-tabular members cannot prove absence.
        with zipfile.ZipFile(path) as archive:
            remaining = LIMIT
            complete = True
            found = False
            for member in archive.infolist():
                if member.is_dir():
                    continue
                if member.file_size >= remaining or not member.filename.lower().endswith((".csv",".tsv",".txt",".dat")):
                    complete = False
                    continue
                remaining -= member.file_size
                found = True
                with archive.open(member) as f, io.TextIOWrapper(f,encoding="utf-8-sig",newline="") as stream:
                    complete = read_table(db, checksum, stream, False) and complete
            return complete and found
    opener = gzip.open if path.suffix == '.gz' else open
    with opener(path,'rt',encoding='utf-8-sig',newline='') as stream:
        return read_table(db, checksum, stream, pc)


def read_table(db, checksum, stream, pc=False):
    import csv
    import math
    for line, header in enumerate(stream,1):
        if header.strip() and not header.startswith('#'):
            break
    else:
        return False
    delim = max(',\t;|',key=header.count)
    keys = [re.sub(r'[\W_]','',s.lower()) for s in next(csv.reader([header],delimiter=delim))]
    periods = [i for i,k in enumerate(keys) if k in ('p','period','perioddays','periodd','orbitalperiod','tceperiod','plorbper','koiperiod')]
    stars = [(i,slug) for i,k in enumerate(keys) for slug in ('tic','kic','epic')
             if k in (slug,slug+'id') or (k=='targetid' and slug=='tic' and pc)]
    if len(periods)!=1 or not stars:
        return False
    complete = True
    rows = csv.reader(stream,delimiter=delim,strict=True)
    for r in rows:
        if not r:
            continue
        if len(r)!=len(keys):
            complete = False
            continue
        try:
            p = float(r[periods[0]])
            if not math.isfinite(p) or p<=0:
                raise ValueError
            for i,prefix in stars:
                ident = re.fullmatch(r'(?:'+prefix+r'[ _-]*)?(\d+)(?:\.0+)?',r[i].strip(),re.I)
                if not ident:
                    complete = False
                    continue
                star = prefix+' '+str(int(ident[1]))
                db.execute('INSERT INTO signals VALUES(?,?,?)',(checksum,star,p))
                if pc and r[keys.index('modellabel')]=='PC':
                    db.execute('INSERT INTO pc VALUES(?,?,?,?,?,?)',
                               (checksum,star,p,float(r[keys.index('tcetime0bt')])+2457000,
                                float(r[keys.index('tceduration')])/24,line+rows.line_num))
        except ValueError:
            complete = False
    return complete and rows.line_num>0


def read_as_shelf(db, checksum, name, raw):
    """The stars and periods of an older file, read by the very reader that reads the newest one for the shelf, so what it does not find was not there.
    True if every table and text in it was read."""
    import prior
    members, whole, found = [(name, raw)], True, set()
    if zipfile.is_zipfile(io.BytesIO(raw)):
        members, room = [], prior.LARGE
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            for m in z.infolist():
                if m.is_dir() or m.filename.lower().rsplit(".",1)[-1] not in prior.TEXT | prior.PACKED:
                    continue
                if m.file_size > min(prior.SMALL,room) or m.flag_bits & 1:
                    whole = False
                    continue
                room -= m.file_size
                members.append((f"{name}/{m.filename}",z.read(m)))
    for member in members:
        text = member[1]
        if text[:2] == b"\x1f\x8b":
            with gzip.open(io.BytesIO(text)) as f:
                text = f.read(prior.LARGE)
        if text[:4] not in (b"PK\x03\x04",b"%PDF") and not re.search(rb"(?i)tic|kic|epic|toi|koi|period",text+member[0].encode()):
            continue    # neither a star nor a period: no signal can stand in it, and a long protocol of a machine takes minutes to read
        rows, wrong = prior.parsed(member)
        whole = whole and not wrong
        for _, header, text, keys, _, _, period in rows:
            if not period and header not in (None,"","json") and not re.search(r"(?i)per|(?<![a-z])p(?![a-z])",header):
                continue    # a table without periods: a light curve has a hundred thousand numbers beside the name of its star
            periods = {float(period)} if period else set(map(float,re.findall(r"(?<![\d.])\d{1,4}\.\d{2,}",text)))
            found.update((checksum,f"{kind} {k.split()[-1]}".lower(),p) for k in keys if k.startswith(("TIC ","KIC ","EPIC ","TOI ","KOI ","# "))
            for kind in (("TIC","KIC","EPIC") if k[0] == "#" else (k.split()[0],)) for p in periods)
    db.executemany("INSERT INTO signals VALUES(?,?,?)",sorted(found))
    return whole


def older_files(db):
    """(record, file, checksum, size, part) of every older edition of a file on the shelf."""
    shelf = dict(db.execute("SELECT name,mark FROM idx.part"))
    history = defaultdict(list)
    for rid, cid, v, *file in db.execute("SELECT record,concept,version,file,checksum,size FROM files"):
        history[cid].append((v,rid,file))
    for group in history.values():
        versions = defaultdict(list)
        for v, rid, file in group:
            versions[v].append((*file,rid))
        for v, rid, (key, digest, _) in group:
            if shelf.get(f"{rid}/{key}") == digest:
                for w in sorted(versions):
                    if w < v:
                        yield from ((old,file,mark,size,f"{rid}/{key}") for file,mark,size,old in listing_dates.earlier_files(versions[w],key,[f[0] for f in versions[v]]) if mark != digest and size < LIMIT)


def collect(folder, out, raw=None, parts=None):
    """Pin changed older files, plus PC catalogues omitted by the general size cap."""
    import csv
    db = opened(out)
    db.execute("ATTACH ? AS idx",(f'file:{folder}/index.sqlite?mode=ro&immutable=1',))
    client = Client(db)
    cache = out.parent / 'downloads'
    cache.mkdir(exist_ok=True)
    targets = sorted(older_files(db))+db.execute("""SELECT record,file,checksum,size,NULL FROM files WHERE record='17707413'
        AND file IN ('vetting_catalog_2-min.csv','vetting_catalog_FFI.csv')""").fetchall()
    for rid,key,digest,size,part in targets:
        if part and parts is not None and part not in parts:
            continue
        if db.execute('SELECT 1 FROM downloads d WHERE checksum=? AND (parsed OR EXISTS(SELECT 1 FROM shelf_read s WHERE s.checksum=d.checksum))',(digest,)).fetchone():
            continue
        if not re.fullmatch('md5:[0-9a-f]{32}',digest) or size>=LIMIT:
            continue
        pc = rid=='17707413' and key.startswith('vetting_catalog_')
        path = cache/(digest[4:]+('.gz' if key.endswith('.gz') else ''))
        local = raw/('exominerpp2_'+key) if raw and pc else None
        ref = None
        try:
            if local and local.is_file():
                path = local
            if not path.exists():
                data,ref = client.fetch(f'{API}/{rid}/files/{urllib.parse.quote(key,safe="")}/content',size)
                if len(data)!=size or hashlib.md5(data).hexdigest()!=digest[4:]:
                    raise ValueError('checksum mismatch')
                path.write_bytes(data)
                del data
            with path.open('rb') as f:
                if path.stat().st_size!=size or hashlib.file_digest(f,'md5').hexdigest()!=digest[4:]:
                    raise ValueError('checksum mismatch')
            with db:
                try:
                    parsed = index_rows(db,digest,path,pc)
                except (csv.Error,UnicodeError,EOFError,zipfile.BadZipFile,RuntimeError):
                    parsed = False
                if not pc and not parsed:
                    parsed = read_as_shelf(db,digest,f"{rid}/{key}",path.read_bytes())
                    db.execute('INSERT OR REPLACE INTO shelf_read VALUES(?)',(digest,))
                db.execute("""INSERT INTO downloads VALUES(?,?,?) ON CONFLICT(checksum) DO UPDATE SET parsed=excluded.parsed""",(digest,ref,int(parsed)))
            if ref and not pc:
                path.unlink()    # its address, checksum and signals stay
            print(rid,key,'complete' if parsed else 'partial',flush=True)
        except (OSError,ValueError) as exc:
            print('unresolved',rid,key,str(exc)[:100],flush=True)
    db.close()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('out', type=Path, nargs='?', help='defaults to days.sqlite in the shelf folder')
    parser.add_argument('--raw',type=Path,help='optional directory of cached ExoMiner++ exports')
    parser.add_argument('--parts',type=Path,help='restrict older downloads to these matched record/file lines')
    args = parser.parse_args(argv)
    if args.out is None:
        args.out = args.folder / "days.sqlite"
    update(args.folder,args.out)
    collect(args.folder,args.out,args.raw,set(args.parts.read_text().splitlines()) if args.parts else None)


if __name__ == "__main__":
    main()
