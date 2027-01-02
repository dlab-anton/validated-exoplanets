"""Shared classification and equivalence rules for archives.Net and the queue."""
from email.utils import parsedate_to_datetime
import re
import math
import time
import urllib.parse

ESA = "gea.esac.esa.int"
TAP = {ESA: "/tap-server/tap", "gaia.aip.de": "/tap", "gaia.ari.uni-heidelberg.de": "/tap"}
CDS = ("cds.unistra.fr", "idia.ac.za", "cfa.harvard.edu")
CHINA = "vizier.china-vo.org"
VIZ = tuple("vizier."+s for s in CDS) + (CHINA,)
SIM = tuple("simbad."+s for s in CDS)
MAST = "mast.stsci.edu"
MANAGED = {"ntrs.nasa.gov", *TAP, *VIZ, *SIM, MAST, "archive.stsci.edu", "stpubdata.s3.amazonaws.com", "archive.eso.org",
           "cds.unistra.fr", "exoplanetarchive.ipac.caltech.edu", "exofop.ipac.caltech.edu"}

# Reviewed evidence only. Keyed by origin, protocol, service, format and table.
# 315, 2026-12-31. Only the per-star CSV from together.held. Raw job CSV differs
# in separators and row order. 200 ordered answers per table, SHA256 of concatenation:
# 5 populated, 195 empty: 2f30a701a0bb800bd8449cac5a84fb80dcc06c4413c6f0870c51e6131cf28f5f
# 6 populated, 194 empty: 1d4305b991f6e57fefbcd437cdb5708badefc3c76926489951ca93aa0407cf53
PROVEN = {
    (ESA, TAP[ESA]+"/async", "together", "csv", "gaiadr4.vari_planetary_transit"): ("gaia.aip.de",),
    (ESA, TAP[ESA]+"/async", "together", "csv", "gaiadr4.gaia_exoplanet_candidates"): ("gaia.aip.de",),
}
SPLIT_COLUMNS = {
    "gaiadr4.vari_planetary_transit": "solution_id source_id transit_reference_time transit_period transit_depth transit_duration num_in_transit",
    "gaiadr4.gaia_exoplanet_candidates": "source_id gaia_candidate_id gaia_confirmed_id known_system origin solution_type comments",
}


def split_copy(ask):
    """The exact, unsaved together.ask job. Never a raw, sync, cone or join request."""
    if (ask.get("url") != "https://"+ESA+TAP[ESA]+"/async" or ask.get("how") != "job"
            or not ask.get("unsaved") or not isinstance(ask.get("data"), str)
            or ask.get("canary") or ask.get("check")):
        return
    data = urllib.parse.unquote(ask["data"])
    match = re.fullmatch(r"REQUEST=doQuery&LANG=ADQL&FORMAT=csv&PHASE=RUN&QUERY=SELECT \* FROM "
                         r"(gaiadr4\.\w+) WHERE source_id IN \(([0-9]+(?:, [0-9]+){0,199})\)", data)
    if not match:
        return
    table, values = match.groups()
    ids = values.split(", ")
    if (table not in SPLIT_COLUMNS or ask.get("split_tag") != table.removeprefix("gaia").replace(".", "_")
            or len(ids) != len(set(ids)) or any(len(i) > 19 for i in ids)):
        return
    for site in PROVEN.get((ESA, TAP[ESA]+"/async", "together", "csv", table), ()):
        yield dict(ask, url="https://"+site+TAP[site]+"/async",
                   split_columns=SPLIT_COLUMNS[table].split(), split_ids=ids)



def gaia_request(ask):
    """Only exact ESA release requests, never a table name or an approximate cone."""
    u = urllib.parse.urlsplit(ask["url"])
    if (u.scheme != "https" or u.netloc != ESA or u.fragment or
            u.path not in (TAP[ESA]+"/sync", TAP[ESA]+"/async", "/data-server/data")):
        return
    data = ask.get("data")
    if data is not None and not isinstance(data, str):
        return
    return [ask.get("how", "get"), ask["url"], data]

# Established exceptions to comparison. Never infer another route from an 'or' URL.
ACCEPTED = {
    'vizier': {VIZ[2]: (VIZ[1], VIZ[0], CHINA)},  # China-VO only for the compared cone or a pinned whole table.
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
    # A job queue is its own service: on 31 December 2026 ESA answered every direct question with HTTP 503 for hours while its jobs took seconds, and one shared pause held both back.
    return (host or urllib.parse.urlsplit(ask['url']).hostname or 'unknown')+'|'+kind(ask)+('-job' if ask.get('how') == 'job' else '')


def tables(ask):
    url, fields, sql = parts(ask)
    if url.hostname in VIZ and url.path.endswith('/asu-tsv'):
        actual = set(fields.get('-source', '').split(','))
        declared = set(ask.get('tables') or ())
        return actual if '' not in actual and declared <= actual else set()
    if url.hostname in (*TAP, *SIM):
        return set(re.findall(r'\b(?:from|join)\s+([\w.]+)', sql.lower()))
    return set()


# Card 243, 31 Dec 2026. IDIA counts and SHA256 of the literal column and
# unit lines followed by sorted field tuples, with duplicates (archives.vizier).
CHINA_WHOLE = {
    'J/AJ/153/208/table1': (62913, 'e16a322f820dab94456d1d6dc41676519f5e35ce601759ee08d0183de50e9167'),
    'J/AJ/153/208/table2': (357, 'bddab0d357e63c0c1ba3078dbba026cfb040d32739a6b9daa592f0c5d02a9c74'),
    'J/AJ/153/208/table3': (1010, '2590a5ef2d13aa8a4c203c2f850649357a3079440655f8e3c127c7ecbdecbfef'),
    'J/AJ/153/208/targets': (1680, 'e2e82d40e5551c111cf1020943d691b94062d0f906dc71151575bff7429dacaf'),
    'J/AJ/153/66/table4': (58, 'afcdc1c2f95686a1e5058bb3bc0ced499fbeeb5c83cc6a56ac78d88546dcb2c9'),
    'J/AJ/153/66/table5': (19, '82c3cdcfbc34a0f5ebc59b1f22bf0bd5b7c0afe77d4042015d3165d9c08255c4'),
    'J/AJ/153/66/table6': (82, '1793ee7fef73fad4dc68c0c8e5ec05615934f7c2c5ae8530fca71a6e99034c1e'),
    'J/AJ/153/66/table7': (64, '7168de179c7b8983b724b0860cd0171fa695d5a5d9804097d3e795272678cec6'),
    'J/AJ/153/71/table2': (3557, '4a5dcc606e004e937a42b9ed5d051b89334dd4fc6ab0a0feb98d5730337304cb'),
    'J/AJ/153/71/table8': (2297, 'c5cc64e70a5e349dc8b3eb293ebd067a99a3f2a3a0cf7db6d6b366c11057b68f'),
    'J/AJ/154/109/table2': (900, '3af36f7543ae980b5c7e59c0348f625dcc9d2015d042c0a3c8e08837f43ae402'),
}


def china_table(ask, url):
    """The single published table form in prior.vizier_tables, never its parent or metadata."""
    if ask.get('how', 'get') != 'get' or ask.get('rows') is None:
        return None
    fields = urllib.parse.parse_qs(url.query, keep_blank_values=True)
    names = fields.pop('-source', [])
    if (len(names) == 1 and names[0] in CHINA_WHOLE and ask['rows'] == CHINA_WHOLE[names[0]][0]
            and (not ask.get('tables') or list(ask['tables']) == names)
            and fields == {'-out.max': ['unlimited'], '-out.all': [''], '-out.add': ['_RAJ,_DEJ']}):
        return names[0]


def china_cone(ask, url):
    """Card 243, 31 Dec 2026. 20/20 named cones, 19 rows, same literal values.

    The full infrared request was truncated. Do not infer all columns, other
    tables, catalogue downloads or a batch rewrite from the 2MASS control.
    """
    if (ask.get('how', 'get') != 'get' or ask.get('rows') is not None
            or list(ask.get('tables') or ()) != ['II/246/out']):
        return False
    fields = urllib.parse.parse_qs(url.query, keep_blank_values=True)
    centers = fields.pop('-c', [])
    if len(centers) != 1 or not re.fullmatch(r'\d+(?:\.\d+)?[+ -]\d+(?:\.\d+)?', centers[0]):
        return False
    return fields == {'-source': ['II/246/out'], '-c.rs': ['5'], '-out': ['2MASS,Jmag,Kmag']}


def accepted_vizier(ask):
    url = urllib.parse.urlsplit(ask['url'])
    if (url.scheme == 'https' and url.path == '/viz-bin/asu-tsv'
            and not ask.get('no_copies') and not ask.get('data')
            and (ask.get('tables') or ask.get('rows') is not None)):
        return tuple(site for site in ACCEPTED['vizier'].get(url.hostname, ())
                     if site != CHINA or china_cone(ask, url) or china_table(ask, url))
    return ()


def copies(ask):
    """Change the endpoint only. Never infer equivalence for a new join, job or file."""
    if ask.get('no_copies'):
        return
    url, fields, _ = parts(ask)
    host = url.hostname
    if host == ESA and ask.get("split_tag"):
        yield from split_copy(ask)
        return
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
            variant = dict(ask, url=url._replace(netloc=other).geturl())
            if other == CHINA and (name := china_table(ask, url)):
                variant['tables'] = [name]
            yield variant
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


REDIRECT_REST = 3600.
REDIRECTS = (301, 302, 303, 307, 308)


def redirect_loop(status, headers, body, url, came):
    """urlopen follows normal redirects. Recognise its loop error and direct self-links."""
    if status not in REDIRECTS:
        return False
    location = headers.get('location') or headers.get('Location')
    if b'infinite loop' in body[:500].lower():
        return True
    if not location:
        return status in (301, 308)  # terminal permanent redirect with nowhere to go
    dest = urllib.parse.urldefrag(urllib.parse.urljoin(came or url, location)).url
    return dest in (url, came)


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
