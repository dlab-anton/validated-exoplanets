"""Join complete, named ASU-TSV tables for one cone, preserving their origins."""
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sqlite3
import struct
import urllib.parse

import source_routes as routes

GALAH = "J/other/PASA/42.51/allstar"
WIDE = "J/MNRAS/506/2269/catalog"
LOCAL = {GALAH: ("galah", 917588, "GALAH survey DR4 (Buder+, 2025)"),
         WIDE: ("wide", 1817594, "Validation of Gaia EDR3 parallaxes (El-Badry+, 2021)")}


def cone(db, ra, dec, radius):
    """Index on (1/50 degree declination band, RA), then exact spherical cut in arcsec."""
    r = radius / 3600
    d = math.radians(dec)
    half = 180 if abs(dec)+r >= 90 else math.degrees(math.asin(min(1., math.sin(math.radians(r))/math.cos(d))))
    lo, hi = ra-half, ra+half
    spans = [(max(0., lo), min(360., hi))]
    if half == 180:
        spans = [(0., 360.)]
    elif lo < 0:
        spans.append((360+lo, 360.))
    elif hi >= 360:
        spans.append((0., hi-360))
    hits = []
    for band in range(math.floor((dec-r)*50), math.floor((dec+r)*50)+1):
        for a, b in spans:
            for x, y, row, recno in db.execute("SELECT ra,dec,row,rowid FROM stars WHERE zone=? AND ra BETWEEN ? AND ?", (band, a, b)):
                e = math.radians(y)
                s = math.sin((e-d)/2)**2 + math.cos(d)*math.cos(e)*math.sin(math.radians(x-ra)/2)**2
                distance = 7200*math.degrees(math.asin(min(1., math.sqrt(s))))
                if distance <= radius:
                    hits.append((distance, x, y, row, recno))
    return sorted(hits)


def pos2000(ra, dec, pmra, pmdec):
    # Gaia mu_alpha* already contains cos(delta). Shift in the tangent plane.
    a, b = math.radians(-16*pmra/3600000), math.radians(-16*pmdec/3600000)
    d = math.radians(dec)
    x = math.cos(d)-b*math.sin(d)
    z = math.sin(d)+b*math.cos(d)
    return (ra+math.degrees(math.atan2(a, x))) % 360, math.degrees(math.atan2(z, math.hypot(x, a)))


def cell(value, fmt, null):
    if isinstance(value, bytes):
        if fmt.startswith("I"):
            return {b'T': '1', b'F': '0'}.get(value, '')
        if fmt == "A5" and value in (b'T', b'F'):
            return 'true' if value == b'T' else 'false'
        return value.decode("ascii").strip(" \0")
    if isinstance(value, float):
        if not math.isfinite(value):
            return ""
        return format(value, "."+fmt.split(".")[1]+("e" if fmt.startswith("D") else "f"))
    return "" if str(value) == null else str(value)


def local(table, query):
    """Only the two explicit query shapes used by ask_surveys and fetch.vizier."""
    if table not in LOCAL:
        return
    base, count, title = LOCAL[table]
    params = urllib.parse.parse_qsl(query, keep_blank_values=True)
    fields = dict(params)
    if len(fields) != len(params):
        return
    full = fields.get("-out.add") == "_RAJ,_DEJ" and fields.get("-out.all") == ""
    expected = {"-source", "-c", "-c.rs", "-out.max", "-out.add"}
    if full:
        if table != GALAH:
            return
        expected.add("-out.all")
    elif fields.get("-out.add") != "_r":
        return
    if fields.keys() != expected:
        return
    pos = re.fullmatch(r"(\d+(?:\.\d+)?)([+ -]\d+(?:\.\d+)?)", fields['-c'])
    if not pos:
        return
    ra, dec = map(float, pos.groups())
    radius, limit = float(fields["-c.rs"]), int(fields["-out.max"])
    if not (0 <= ra <= 360 and -90 <= dec <= 90 and 0 < radius <= 24 and limit > 0):
        return
    home = Path(os.environ.get("AUTOLAB_CATALOG_COPIES", "/mnt/storage/autolab/catalog_copies"))
    path = home / (base+".sqlite")
    if not path.is_file():
        return
    db = sqlite3.connect(path.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)
    try:
        meta = json.loads(db.execute("SELECT info FROM meta").fetchone()[0])
        if meta["table"] != table or meta["rows"] != count:
            return
        hits = cone(db, ra % 360, dec, radius)
    finally:
        db.close()
    if len(hits) > limit:   # do not silently discard evidence
        return
    layout = meta["layout"]
    unpack = struct.Struct(">"+"".join(c[2] for c in layout)).unpack
    names = [c[0] for c in layout] if full else meta["default"]
    header = ["_RAJ2000", "_DEJ2000", "_r", "recno"] if full else ["_r"]
    header += names
    if table == WIDE:
        header += ["_RA.icrs", "_DE.icrs"]
    lines = [f"#RESOURCE=local_{base}", "#Name: "+table.rsplit("/", 1)[0], "#Title: "+title,
             "#Table "+base, "#Name: "+table, "\t".join(header), "\t".join(["---"]*len(header))]
    for distance, x, y, raw, recno in hits:
        values = {n: cell(v, fmt, null) for (n, fmt, _, null), v in zip(layout, unpack(raw))}
        if table == GALAH:
            values["RAJ2000"] = f"{x:015.11f}"
            values["DEJ2000"] = f"{y:+015.11f}"
        cells = [f"{distance:.3f}"]
        if full:
            # The CDS allstar file follows the FITS row order. Its extra coordinates
            # are generated from the two F15.11 catalogue positions.
            cells = [values["RAJ2000"]+"00", values["DEJ2000"]+"00", *cells, str(recno)]
        cells.extend(values[k] for k in names)
        if table == WIDE:
            # VizieR computes the separation at the catalogue epoch. Only
            # the two additional ICRS columns are propagated to J2000.
            pmra, pmdec = float(values["pmRA1"]), float(values["pmDE1"])
            x0, y0 = pos2000(x, y, pmra, pmdec)
            cells.extend([f"{x0:023.19f}", f"{y0:+023.19f}"])
        lines.append("\t".join(cells))
    source = {k: meta[k] for k in ("url", "at", "sha256", "bytes")}
    return ("\n".join(lines)+"\n").encode(), dict(source, local=path.name)


def eligible(ask):
    if not ask.get("tables") or ask.get("rows") is not None or ask.get("check") or ask.get("or"):
        return False
    if ask.get("how", "get") != "get" or ask.get("data") or ask.get("no_copies"):
        return False
    url = urllib.parse.urlsplit(ask["url"])
    # The caller may already have selected one of the accepted VizieR sites.
    if url.scheme != "https" or url.path != "/viz-bin/asu-tsv" or url.hostname not in routes.VIZ:
        return False
    fields = urllib.parse.parse_qs(url.query, keep_blank_values=True)
    sources = fields.get("-source", [])
    return (len(sources) == 1 and "-c" in fields and "-c.rs" in fields
            and sources[0].split(",") == list(ask["tables"]))


class Join:
    def __init__(self, ask):
        self.ask = ask
        self.parts = {}
        self.sources = {}
        self.first = None
        self.query = urllib.parse.urlsplit(ask["url"]).query

    def missing(self):
        return [t for t in self.ask["tables"] if t not in self.parts]

    def narrow(self, variant):
        if not self.parts:
            return variant
        tables = self.missing()
        url = urllib.parse.urlsplit(variant["url"])
        query = re.sub(r"(^|&)-source=[^&]*", lambda m: m[1]+"-source="+urllib.parse.quote(",".join(tables)), url.query)
        return dict(variant, url=url._replace(query=query).geturl(), tables=tables)

    def take(self, done, body):
        """Keep only requested table sections, including explicitly named empty tables."""
        # The first reply supplies the envelope. Preserve catalogue titles for prior.
        if b"****Unclosed" in body or b"****(Skipped)" in body:
            return
        # archives.vizier has checked that the only such messages identify absent tables.
        clean = re.sub(rb"(?m)^#INFO[ \t]+(?:Error|Fatal)\w*=Table or Catalog not found: [^\n]*\n?", b"", body)
        groups = re.split(rb"(?m)(?=^#RESOURCE=)", clean)
        raw_header = groups[0].split(b"#Table", 1)[0]
        source = dict(url=done.get("came_from") or done["url"], at=done["at"],
                      bytes=len(body), sha256=hashlib.sha256(body).hexdigest())
        # A multipart reply may repeat every resource once per cone. After
        # splitting, the first section can be empty and the last one populated.
        wanted = set(self.missing())
        for group in groups:
            prefix, *blocks = re.split(rb"(?m)(?=^#Table\b)", group)
            for block in blocks:
                match = re.search(rb"(?m)^#Name: ([^\s]+)", block)
                if not match:
                    continue
                name = match[1].decode(errors="replace")
                if name not in wanted:
                    continue
                if not self.first:
                    self.first = dict(done)
                    self.header = raw_header
                self.parts.setdefault(name, []).append((prefix if prefix.startswith(b"#RESOURCE=") else b"")+block)
                self.sources[name] = source
        if not self.first:
            return
        for name in self.missing():
            try:
                got = local(name, self.query)
            except (OSError, sqlite3.Error, ValueError, KeyError, TypeError, IndexError, struct.error):
                got = None
            if got:
                self.parts[name], self.sources[name] = [got[0]], got[1]

    def result(self):
        if not self.first:
            return None, None
        done = dict(self.first, table_sources=self.sources)
        if self.missing():
            return dict(done, error="VizieR left out "+", ".join(self.missing())), None
        blocks = [block.rstrip(b"\r\n") for t in self.ask["tables"] for block in self.parts[t]]
        header = re.sub(rb"(?m)^#INFO\s+CatalogsExamined=\d+[^\n]*\n?", b"", self.header)
        if b"#INFO" not in header:
            header += b"#INFO\tVizieR joined tables\n"
        body = b"\n".join([header.rstrip(b"\r\n"), *blocks])+b"\n"
        done.update(bytes=len(body), sha256=hashlib.sha256(body).hexdigest(), error=None)
        return done, body
