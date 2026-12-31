"""Shared classification and equivalence rules for archives.Net and the queue."""
from email.utils import parsedate_to_datetime
import re
import math
import time
import urllib.parse

ESA = "gea.esac.esa.int"
TAP = {ESA: "/tap-server/tap", "gaia.aip.de": "/tap", "gaia.ari.uni-heidelberg.de": "/tap"}
CDS = ("cds.unistra.fr", "idia.ac.za", "cfa.harvard.edu")
VIZ = tuple("vizier."+s for s in CDS)
SIM = tuple("simbad."+s for s in CDS)
MAST = "mast.stsci.edu"
MANAGED = {*TAP, *VIZ, *SIM, MAST, "archive.stsci.edu", "stpubdata.s3.amazonaws.com", "archive.eso.org",
           "cds.unistra.fr", "exoplanetarchive.ipac.caltech.edu", "exofop.ipac.caltech.edu"}

# Reviewed evidence only. Keyed by origin, protocol, service, format and table.
PROVEN = {}
# Established exceptions to comparison. Never infer another route from an 'or' URL.
ACCEPTED = {
    'vizier': {VIZ[2]: (VIZ[1], VIZ[0])},  # Harvard asu-tsv with tables or row count, verified by archives.vizier.
    'eso': (VIZ[2], VIZ[1]),  # Explicit ESO cone forms only, checked against B/eso/eso_arc.
    'simbad': SIM,  # Explicit SIMBAD TAP forms only, other literature searches cover late references.
    'sesame': {'cds.unistra.fr': '/cgi-bin', VIZ[2]: '/viz-bin', VIZ[1]: '/viz-bin'},  # Same Sesame S query, prior checks the resolver against a known star.
}
SESAME = '/nph-sesame/-oxpFI/S'
SIMBAD_WARNING = ("This SIMBAD copy may miss the newest references. IDIA and Harvard differed "
                  "for 9 of 20 stars. arXiv, ADS and Crossref are asked separately.")


def qualify(done):
    if urllib.parse.urlsplit(done.get('url', '')).hostname in SIM and not done.get('error'):
        done['warning'] = SIMBAD_WARNING
    return done

# Files: archives.copy_of says which families were compared.


def parts(ask):
    url = urllib.parse.urlsplit(ask['url'])
    data = ask.get('data') or ''
    if isinstance(data, bytes):
        data = data.decode('latin1')
    query = url.query + '&' + str(data)
    fields = {k.lower(): v for k, v in urllib.parse.parse_qsl(query)}
    return url, fields, fields.get('query', '')


def kind(ask):
    url, fields, sql = parts(ask)
    path = url.path.lower()
    if ('/data-server/' in path or '/download/file' in path or 'get_file.php' in path or
            path.endswith(('.fits', '.fits.gz', '.pdf', '.zip', '.tar', '.gz'))):
        return 'file'
    if 'sesame' in path or 'sim-id' in path or 'gototicid' in path:
        return 'name'
    if 'asu-tsv' in path and isinstance(ask.get('data'),bytes) and b'name="-c"' in ask['data']:
        return 'cone'
    if 'sim-script' in path:
        return 'cone' if 'query coo' in fields.get('script', '').lower() else 'name'
    if re.search(r'\bjoin\b', sql, re.I):
        return 'tap-join'
    if ('-c' in fields or '-c.rs' in fields or 'cone' in path or 'tesscut' in path
            or '.cone' in fields.get('request','').lower()
            or re.search(r'\b(?:circle|contains|distance)\s*\(', sql, re.I)):
        return 'cone'
    if (sql and ('tap' in path or re.match(r'\s*select\b', sql, re.I))) or '/tap/' in path or 'sim-tap/' in path:
        return 'tap-small'
    if 'asu-tsv' in path:
        return 'catalogue'
    return 'lookup'


def service(ask, host=None):
    return (host or urllib.parse.urlsplit(ask['url']).hostname or 'unknown')+'|'+kind(ask)


def tables(ask):
    url, fields, sql = parts(ask)
    if url.hostname in VIZ and url.path.endswith('/asu-tsv'):
        actual = set(fields.get('-source', '').split(','))
        declared = set(ask.get('tables') or ())
        return actual if '' not in actual and declared <= actual else set()
    if url.hostname in (*TAP, *SIM):
        return set(re.findall(r'\b(?:from|join)\s+([\w.]+)', sql.lower()))
    return set()


def accepted_vizier(ask):
    url = urllib.parse.urlsplit(ask['url'])
    if (url.scheme == 'https' and url.path == '/viz-bin/asu-tsv'
            and not ask.get('no_copies') and not ask.get('data')
            and (ask.get('tables') or ask.get('rows') is not None)):
        return ACCEPTED['vizier'].get(url.hostname, ())
    return ()


def copies(ask):
    """Change the endpoint only. Never infer equivalence for a new join, job or file."""
    if ask.get('no_copies'):
        return
    url, fields, _ = parts(ask)
    host = url.hostname
    if url.scheme != 'https' or ask.get('data'):
        return
    resolvers = ACCEPTED['sesame']
    if host in resolvers and url.path == resolvers[host]+SESAME and url.query:
        for site, prefix in resolvers.items():
            if site != host:
                yield dict(ask, url=url._replace(netloc=site, path=prefix+SESAME).geturl())
        return
    accepted = accepted_vizier(ask)
    if accepted:
        for other in accepted:
            yield dict(ask, url=url._replace(netloc=other).geturl())
        return
    if host == MAST and url.path.lower().endswith('/download/file'):
        import archives
        copy = archives.verified_copy(fields.get('uri',''))
        if copy:
            yield dict(ask, url=copy)
        return
    requested = tables(ask)
    if not requested:
        return
    if host == ESA and url.path == TAP[ESA]+'/sync':
        targets = set(TAP)-{ESA}
    elif host in VIZ and url.path == '/viz-bin/asu-tsv':
        targets = set(VIZ)-{host}
    elif host in SIM and url.path == '/simbad/sim-tap/sync':
        targets = set(SIM)-{host}
    else:
        return
    for table in requested:
        targets.intersection_update(PROVEN.get((host, url.path, kind(ask), fields.get('format','').lower(), table), ()))
    for other in sorted(targets):
        path = TAP[other]+'/sync' if host == ESA else url.path
        yield dict(ask, url=url._replace(netloc=other, path=path).geturl())


def alternatives(ask):
    """Only explicit, established forms may change both site and request shape."""
    home = urllib.parse.urlsplit(ask['url'])
    for form in ask.get('or') or ():
        other = urllib.parse.urlsplit(form.get('url',ask['url']))
        if other.hostname == home.hostname:
            yield form
        elif ask.get('no_copies') or home.scheme != 'https' or other.scheme != 'https':
            continue
        elif (home.hostname in ACCEPTED['simbad'] and other.hostname in ACCEPTED['simbad']
              and home.path == '/simbad/sim-tap/sync'
              and other.path in ('/simbad/sim-tap/sync', '/simbad/sim-tap/async')):
            yield form
        elif (home.hostname == 'archive.eso.org' and home.path == '/tap_obs/async'
              and other.hostname in ACCEPTED['eso'] and other.path == '/viz-bin/asu-tsv'
              and form.get('tables') == ['B/eso/eso_arc'] and form.get('eso_cone') == ask.get('eso_cone')
              and ask.get('eso_cone') and tables(form) == {'B/eso/eso_arc'}):
            yield form


def variants(ask):
    yield ask
    for form in (*alternatives(ask), *copies(ask)):
        variant = dict(ask, **form)
        variant.pop('or', None)
        yield variant


def refusal(status, headers, body, now=None):
    """Return (is_limit, minimum_delay). Retry-After accepts seconds or HTTP-date."""
    text = ' '.join(re.sub(r'<[^>]*>', ' ', body[:8000].decode(errors='replace')).split())
    limited = status == 429 or (status != 200 or body.lstrip().startswith(b'<') or len(body)<1000) and bool(
        re.search(r'\btoo many requests\b|\brate limit exceeded\b', text, re.I))
    raw = headers.get('retry-after') or headers.get('Retry-After')
    delay = 0.
    if raw is not None:
        try:
            delay = float(raw)
        except (ValueError, TypeError):
            try:
                delay = parsedate_to_datetime(raw).timestamp() - (time.time() if now is None else now)
            except (ValueError, TypeError, OverflowError):
                pass
    if not math.isfinite(delay):
        delay = 0.
    if limited:
        named = re.search(r'\bretry-after\s*[:=]\s*(\d+)', text, re.I)
        if named:
            delay = max(delay, int(named[1]))
        match = re.search(r'(?:retry|try again|wait|after|in)\D{0,18}(\d+)\s*(second|minute|hour|day|sec|min|hr|s\b|m\b|h\b)', text, re.I)
        if match:
            delay = max(delay, int(match[1])*dict(s=1,m=60,h=3600,d=86400)[match[2][0].lower()])
    return limited, max(0., delay) or (60. if limited else 0.)


def compare(primary, mirror):
    """None only for 20 complete pairs. Each answer is (column names, raw rows)."""
    if len(primary) != 20 or len(mirror) != 20:
        return 'need twenty pairs'
    seen = False
    for i, (left, right) in enumerate(zip(primary, mirror), 1):
        if not left or not right:
            return f'{i}: missing answer'
        columns, rows = left
        other, values = right
        if not columns or len(set(columns)) != len(columns) or sorted(columns) != sorted(other):
            return f'{i}: columns differ or ambiguous'
        if any(len(r) != len(columns) for r in (*rows, *values)):
            return f'{i}: incomplete row'
        seen |= bool(rows)
        if len(rows) != len(values):
            return f'{i}: {len(rows)} vs {len(values)} rows'
        order = [other.index(c) for c in columns]
        for a, b in zip(sorted(map(tuple,rows)), sorted(tuple(r[j] for j in order) for r in values)):
            for c, x, y in zip(columns, a, b):
                if x != y:
                    return f'{i}: {c} differs: {x!r} vs {y!r}'
    return None if seen else 'only empty answers'


def changed_site(url, final_url):
    """A redirect is not evidence for a different archive site."""
    if not final_url or url == final_url:
        return None
    origin = urllib.parse.urlsplit(url).hostname
    dest = urllib.parse.urlsplit(final_url).hostname
    if origin in MANAGED and origin not in (MAST,'archive.stsci.edu','stpubdata.s3.amazonaws.com') and dest != origin:
        return f'unverified redirect from {origin} to {dest}'
