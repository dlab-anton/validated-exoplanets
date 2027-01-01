"""Offline, finding-scoped comparisons. Nothing here casts a vote."""
from collections import defaultdict
from contextlib import closing
import csv
from datetime import date
from functools import lru_cache
import json
import math
from pathlib import Path
import re
import sqlite3

import first_lister
import verdict as vd


def positive(x):
    try:
        v = float(x)
        if v > 0 and math.isfinite(v):
            return v
    except (TypeError, ValueError):
        pass


def archive(tic, shelf):
    """Exact TIC join on both dated indexes. Keep conflicting default periods visible."""
    if not re.fullmatch(r'[1-9]\d*', tic):
        return None
    key = 'TIC ' + tic
    days, planets = [], set()
    for table in ('nea_comp', 'nea_ps'):
        home = shelf / table
        try:
            meta = json.loads((home / 'meta.json').read_text())
            if meta['id'] != table or not meta['rows']:
                return None
            days.append(str(date.fromisoformat(meta['at'][:10])))
            uri = (home / 'index.sqlite').resolve().as_uri() + '?mode=ro'
            with closing(sqlite3.connect(uri, uri=True)) as db:
                if db.execute('SELECT count(*) FROM row').fetchone()[0] != meta['rows']:
                    return None
                for head, text in db.execute('SELECT head,text FROM row JOIN name ON name.row=row.id WHERE name.name=?', (key,)):
                    cols = next(csv.reader([head.lstrip(',')]))
                    row = dict(zip(cols, next(csv.reader([text])), strict=True))
                    if row['tic_id'] != key or not row['pl_name'].strip():
                        return None
                    if table == 'nea_ps' and row['default_flag'] != '1':
                        continue
                    planets.add((row['pl_name'].strip(), positive(row['pl_orbper'])))
        except (OSError, ValueError, KeyError, TypeError, csv.Error, sqlite3.Error, StopIteration):
            return None
    return '/'.join(dict.fromkeys(days)), sorted(planets, key=str)


def relation(p, q):
    # Same conservative conflicts as findings.known_planets_from_archive.
    if not p or not q:
        return 'unknown'
    for ratio, label in ((1, 'P'), (.5, 'P/2'), (2, '2P'), (1/3, 'P/3'), (3, '3P')):
        if abs(p * ratio / q - 1) < .01:
            return label
    return 'other'


def sisters(record, bundle, numbers):
    """{signal: planet} for the signals that NASA's archive has as planets of this star at this very period. They are not in question any more; what speaks only of them says nothing about the other signals."""
    out = {}
    for n in numbers:
        ids, _, _ = first_lister.star_ids_from_record(Path(record), n)
        tic, p = str(ids.get('tic') or ''), positive(vd.number(vd.read(Path(record)/f'planet_{n}.json'), 'period'))
        given = str((bundle.get('star') or {}).get('tic') or '')
        data = archive(tic, first_lister.default_shelf()) if tic and p and given in ('', tic) else None
        names = [name for name, q in (data or ('', []))[1] if relation(p, q) == 'P']
        if names:
            out[n] = names[0]
    return out


def sisters_line(known, numbers):
    """For findings about the whole star. Empty where no planet is known, or where nothing else is left in question."""
    if not known or not set(numbers) - set(known):
        return ''
    return ("NOT IN QUESTION: "+', '.join(f"{n} is {name} in NASA's archive (same period)" for n, name in sorted(known.items()))
            + ". What speaks only of it is no obstacle: not this signal. What speaks of the star, or of "+', '.join(sorted(set(numbers)-set(known)))+", keeps its full weight.")


def archive_line(tic, data, periods, star=False):
    """star: for a finding about the whole star. There a signal that is a known planet itself is no obstacle to the others."""
    if data is None:
        return ''
    day, planets = data
    items = ', '.join(f'{name} {q or "?"}d' for name, q in planets)
    out = [f'NASA nea_comp/nea_ps(default) {day} TIC {tic}: '+(items or 'no rows (not clearance)')]
    for n, p in periods.items():
        if not planets:
            break
        matches = [(name, relation(p, q)) for name, q in planets if relation(p, q) != 'other']
        if matches:
            itself = star and all(label == 'P' for _, label in matches) and any(p and all(relation(p, q) == 'other' for _, q in planets) for p in periods.values())
            result = ('not in question: is ' if itself else 'OBSTACLE ') + ', '.join(f'{name} {label}' for name, label in matches)
        else:
            result = 'different periods'
        out.append(f'{n} ({p or "?"}d): {result}')
    return '; '.join(out)


@lru_cache(maxsize=1)
def robo_table():
    # Baranec et al. 2016 Table 5, original TeX SHA256 1311993f1db80cba...
    with Path(__file__).with_name('robo_ao_ii.csv').open() as stream:
        return {row['KOI']: row['Companion?'] for row in csv.DictReader(stream)}


def robo_line(hit, names, text):
    if not any(a.get('id') == 'arXiv:1604.08604' for a in hit.get('addresses', ())):
        return ''
    if not re.search(r'(?i)table\s*5\b|Companion\?|full robo-ao observation list', text):
        return ''
    hosts = {int(m[1]) for name in names if (m := re.fullmatch(r'(?i)KOI[ -]?(\d+)', str(name)))}
    if len(hosts) != 1:
        return ''
    prefix = f'K{hosts.pop():05d}.'
    out = []
    for key, flag in robo_table().items():
        if key.startswith(prefix) and re.search(r'(?<!\w)'+re.escape(key)+r'(?!\d)', text):
            out.append(key+' Companion? '+('YES (obstacle)' if flag else 'blank (none reported here)'))
    return 'Baranec 2016 arXiv:1604.08604 Table 5 '+', '.join(out) if out else ''


RV = re.compile(r'(?i)\b(?:TRES|RVs?|Vrad|radial[- ]velocit\w*|velocit\w* (?:variation|offset|difference)|multi-order velocities)\b')
ROT = re.compile(r'(?i)\b(?:rot|p_?rot|rotation(?:al)?|starspots?|spots?|variable host|variable star|stellar variability|rot_alias)\b')
CLAIM = re.compile(r'(?i)\b(?:validated|confirmed|known|named) (?:transiting )?(?:exo)?planet|prior (?:planet|validation) claim|pl_name\b|(?:kepler|k2|toi|wasp|hat-p)[ -]?\d+\s*(?-i:[b-z])\b')


# Only explicit differences in notes, never v sin i, an absolute RV or a
# guessed uncertainty. This checks the scale, not the companion's mass.
OFFSET = re.compile(r'(?i)\b(?:offset|difference|shift)\s*(?:of|is|=|:)?\s*[+−-]?(\d+(?:\.\d+)?)\s*(k?m)/s\b')
CAUTION = re.compile(r'(?i)\b(?:SB[12]|FP|EB|APC|false positive|companion|binary|composite|double[- ]lined|'
                     r'second(?:ary)? (?:set of )?(?:spectral )?lines?|two (?:sets of )?lines|'
                     r'(?:too (?:rapid|fast)|rapid(?:ly)? rotat)\w*)\b')


def velocity_line(n, p, mass, note=''):
    if not positive(p) or not positive(mass):
        return ''
    k13, k80 = (1000 * vd.pull(m, p, mass) for m in (13, 80))
    offsets = [float(m[1])*(1000 if m[2].lower()=='km' else 1) for m in OFFSET.finditer(note)]
    detail = ''
    if offsets:
        detail = f'; max quoted offset {max(offsets):g} m/s '+('< K13' if max(offsets)<k13 else '>= K13; obstacle')
    if CAUTION.search(note):
        detail += '; independent caution in note, keep obstacle'
    return (f'{n} planet.period {p}d, star.star_mass {mass:g} Msun: circular i=90° '
            f'K13={k13:.6g}, K80={k80:.6g} m/s (13,80 Mj; verdict.pull)'+detail)


def rotations(note, row):
    """Use labelled observations, never the reader's inferred period or another row."""
    fields = dict(zip(row.get('columns') or (), row.get('values') or ()))
    if positive(fields.get('Prot')):
        yield positive(fields['Prot']), positive(fields.get('e_Prot'))
        return
    label = r'\b(?:P_?rot|rotation(?:al)? period|spot period)'
    if re.search(r'(?i)\btype\s*[=:]?\s*ROT\b', note):
        label = rf'(?:{label}|\bPeriod)'
    error = re.search(r'(?i)\be_Prot\s*[=:]?\s*(\d+(?:\.\d+)?)', note)
    for m in re.finditer(rf'(?i){label}\s*(?:[=:~]|of|is)?\s*(\d+(?:\.\d+)?)(?:\s*(?:±|\+/?-)\s*(\d+(?:\.\d+)?))?(?![\d.])', note):
        if re.match(r'\s*(?:h(?:ours?|rs?)?|min\w*|s|yr\w*)\b', note[m.end():], re.I):
            continue
        if positive(m[1]):
            yield float(m[1]), positive(m[2] or (error and error[1]))


# The periods between which the search weighs waves of the star against its dips (decide.WAVES, a test holds the two together).
WAVE_DAYS = .05, 14.
SOURCES = dict(
    sweet=("Thompson et al. (2018, ApJS 235, 38, arXiv:1710.06758), appendix A.3.2 (SWEET): a sine at half, once and twice the period of the signal. "
           "The variability is called the cause only with a signal-to-noise above 50, an amplitude above the depth of the dip and a period below 5 days."),
    windows="Tschudi, arXiv:2607.23781, Table A1, the 3 % windows of the rotation flag; with the stated error of the rotation, and the third harmonics (own addition).",
    rivals=("Own addition: our search gives the star waves of its own (a sine and its half, amplitude and phase free in each light curve) and weighs them against the dips. "
            "A signal is settled only where all other explanations together have less than 1 chance in 148 (Kass & Raftery 1995, section 3.2)."),
)


def multiples(p, rot, err=None):
    """Tschudi, arXiv:2607.23781 Table A1, 03s rotation flag. Include uncertainty overlap and third harmonics; a flag is not a rejection."""
    return [s for scale, s in ((.5,'P/2'), (1,'P'), (2,'2P'), (1/3,'P/3'), (3,'3P'))
            if abs(p*scale - rot) <= .03*rot + (err or 0)]


def star_waves(explanation, n, p):
    """(what the search says of the star's own waves beside this signal, the found ones close to its period), or None where it did not settle the signal."""
    signals = (explanation or {}).get('signals') or {}
    mine = signals.get(n) or {}
    q = positive(mine.get('period'))
    if mine.get('end') != 'settled' or not q or abs(q/p-1) > .001:    # the answer has to be about this very period
        return None
    found = sorted((positive(x.get('period')), x.get('depth_ppm')) for x in signals.values()
                   if x.get('end') == 'a wave' and positive(x.get('period')))
    close = [(w, m) for w, _ in found if (m := multiples(p, w))]
    said = ', '.join(f'{w:g}d ~{much:g} ppm'+(' '+'/'.join(multiples(p, w)) if multiples(p, w) else '') for w, much in found) or 'none'
    return (f"explanation.json: waves of the star itself between {WAVE_DAYS[0]:g} and {WAVE_DAYS[1]:g} d were weighed against these dips in the same light, and the dips stay "
            f"(settled, chance of error {mine.get('chance_of_error')}, depth {mine.get('depth_ppm')} ppm); waves found beside them: {said}. "
            "Published test (Thompson et al. 2018, A.3.2): variability is the cause only with an amplitude above the depth and a period below 5 d"), close


def waves_line(n, p, rules, periods, explanation=None):
    if not p:
        return ''
    rule = next((r for r in rules if r.get('rule') == 'no waves beside the dip'), {})
    why = rule.get('why') or ''
    clear = rule.get('state') == 'HOLDS' and 'show no clear wave' in why
    result = 'clear' if clear else 'open'
    searched = star_waves(explanation, n, p)
    if searched and searched[1]:
        result = 'open'    # the star does have a wave there
    tests = []
    for rot, err in sorted(set(periods), key=str):
        near = multiples(p, rot, err)
        # A stated rotation close to the period is answered where our search looked for a wave of all these periods and found none there.
        seen = searched and not searched[1] and all(WAVE_DAYS[0] <= x <= WAVE_DAYS[1] for x in (rot-(err or 0), rot+(err or 0), p))
        tests.append(f'Prot {rot}'+(f'±{err}' if err else '')+'d '+('/'.join(near)+(', no wave of the star there in our light' if seen else '') if near else 'outside 3% windows'))
        if near and not seen:
            result = 'open'
    if not tests:
        tests.append('Prot unknown')
        if not searched:
            result = 'open'
    check = (rule.get('state', 'missing') + ' ' + why).strip()
    return (f'{n} verdict.json no waves beside the dip: {check}; '
            f'P/2,P,2P={p/2:g},{p:g},{2*p:g}d; '+', '.join(tests)+(f'; {searched[0]}' if searched else '')+f'; rotation {result}')


def imaging(note):
    """Measured separations only. Do not pick up seeing, FoV or search radii."""
    wds = dict(re.findall(r'\b(sep[12]|pa[12]|mag[12])\s*=\s*([\d.]+)', note, re.I))
    wds = {k.lower(): v for k, v in wds.items()}
    if positive(wds.get('sep2')):
        yield float(wds['sep2']), f'PA {wds.get("pa2","?")}°, mags {wds.get("mag1","?")}/{wds.get("mag2","?")}', wds.get('pa2')
        return
    # The requested 4–10 arcsec comparison for generic nearest-star fields
    # is a display filter. Keep all explicitly measured imaging companions.
    for dist in re.findall(r'"nearest_capable_arcsec"\s*:\s*(\d+(?:\.\d+)?)', note):
        if 4 <= float(dist) <= 10:
            yield float(dist), 'nearest capable, Δmag ?', None
    unit = r'(?:["″]|arc[ -]?sec(?:onds?)?\b)'
    for m in re.finditer(r'(?i)(?:(\d+(?:\.\d+)?) mag fainter in (\w+) at |(?:companion|neighbou?r|secondary)(?: star)? (?:at |of )?)(\d+(?:\.\d+)?)\s*'+unit, note):
        yield float(m[3]), (f'Δ{m[2]} {m[1]}' if m[1] else 'Δmag ?'), None
    for m in re.finditer(r'(?i)(\d+(?:\.\d+)?)\s*'+unit+r'\s+(?:companion|neighbou?r)\b', note):
        yield float(m[1]), 'Δmag ?', None


def table_detections(row, excerpt, names):
    """Read known schemas only. In a multi-row table require the exact KOI."""
    fields = dict(zip(row.get('columns') or (), row.get('values') or ()))
    tail = excerpt.splitlines()[-2:]
    if not fields and len(tail) == 2 and ' | ' in tail[0]:
        cols, values = (line.split(' | ') for line in tail)
        if len(cols) == len(values):
            fields = dict(zip(cols, values))
    hosts = {int(m[1]) for name in names if (m := re.fullmatch(r'(?i)KOI[ -]?(\d+)', str(name)))}
    # Wang et al., J/ApJ/783/4 table 4.
    if (str(fields.get('KOI')).isdigit() and hosts == {int(fields['KOI'])}
            and 'DKpmag' in fields and 'PA' in fields and positive(fields.get('Sep'))):
        yield float(fields['Sep']), f'ΔKp {fields["DKpmag"]} PA {fields["PA"]}°', str(fields['PA'])
    for prefix in ('closest_', 'closest_new_'):
        sep = positive(fields.get(prefix+'sep'))
        if sep and fields.get(prefix+'dmag_f146'):
            pa = fields.get(prefix+'pa')
            yield sep, f'ΔF146 {fields[prefix+"dmag_f146"]} PA {pa or "?"}°', str(pa or '')
    nearest = positive(fields.get('nearest_capable_arcsec'))
    if nearest and 4 <= nearest <= 10:
        yield nearest, 'nearest capable, Δmag ?', None
    for entry in row.get('passages') or ():
        head = entry.get('header') or ''
        if not all(k in head for k in (r'\colhead{Dist}', r'\colhead{Dist Err}', r'\colhead{P.A.', r'\colhead{$\Delta$mag', 'Ks')):
            continue
        for line in (entry.get('passage') or '').splitlines():
            cols = [c.strip() for c in line.split('&')]
            if len(cols) != 14 or not re.fullmatch(r'K\d+', cols[0]) or hosts != {int(cols[0][1:])}:
                continue
            if positive(cols[9]):
                yield float(cols[9]), f'±{cols[10]}″ ΔKs {cols[12]} PA {cols[11]}°', cols[11]


def angle(host, obj):
    """Position angle east of north on the sphere, at the catalogue epoch."""
    try:
        d, d0 = map(math.radians, (float(obj['dec']), float(host['dec'])))
        a = math.radians(float(obj['ra']) - float(host['ra']))
        return math.degrees(math.atan2(math.sin(a), math.cos(d0)*math.tan(d)-math.sin(d0)*math.cos(a))) % 360
    except (TypeError, ValueError, KeyError):
        return None


def imaging_lines(n, note, detections, catalogue, pl, fp, radius):
    pixels = {str(s.get('who')) for s in pl.get('sources', ()) if not s.get('target')}
    checks = {m[1]: f'checks[{i}] {c.get("state","?")} '+('excluded' if 'left out' in c.get('why','') else '')
              for i,c in enumerate(fp.get('checks', ())) if (m := re.match(r'neighbour (\d+) at ', c.get('what','')))}
    aliases = defaultdict(set)
    for label, _, obj in catalogue:
        if label == 'TIC' and obj.get('GAIA') and obj.get('ID'):
            aliases[obj['GAIA']].add(obj['ID'])
    count = re.search(r'(\d+) companion star\(s\) detected', note)
    if count and int(count[1]) > len(detections):
        yield f'{n} only {len(detections)}/{count[1]} separations given; incomplete, obstacle'
    for sep, mag, pa in detections:
        matches = []
        for label, host, obj in catalogue:
            dist = positive(obj.get('arcsec') or obj.get('dstArcSec'))
            if not dist or abs(dist - sep) > radius:
                continue
            theta = angle(host, obj)
            if theta is not None and pa and re.fullmatch(r'\d+(?:\.\d+)?', pa):
                delta = math.radians(theta - float(pa))
                if math.hypot(dist*math.cos(delta)-sep, dist*math.sin(delta)) > radius:
                    continue
            key = obj.get('ID') or obj.get('source_id')
            names = {key, obj.get('GAIA')} - {None, ''}
            if len(aliases[key]) == 1:
                names.update(aliases[key])
            band, field = ('T','Tmag') if label=='TIC' else ('G','phot_g_mean_mag')
            brightness = f'{band} {host.get(field) or "?"}/{obj.get(field) or "?"}'
            direction = '' if theta is None else f' PA {theta:.1f}°'
            pixel = 'yes' if pixels & names else '?'
            odds = ','.join(checks[k] for k in sorted(names) if k in checks) or '?'
            matches.append(f'{label} {key} {dist:.3f}″{direction} {brightness} planet.sources={pixel} fpp={odds}')
        yield (f'{n} note {sep:g}″ {mag}; within {radius}″ (possible only, bands differ): '+
               ('; '.join(matches) if matches else 'no match; obstacle'))


def neighbours(rec, cat):
    for source, label in (('tic','TIC'), ('gaia_dr3','DR3'), ('gaia_dr4','DR4')):
        path = rec / (source + '_neighbours.csv')
        host = (cat.get(source) or {}).get('star') or {}
        key = 'ID' if label == 'TIC' else 'source_id'
        if host.get(key) and path.is_file():
            with path.open(encoding='utf-8-sig', newline='') as stream:
                for obj in csv.DictReader(stream):
                    if obj.get(key) and obj[key] != str(host[key]):
                        yield label, host, obj


DURATION = re.compile(r'(?i)\btransit (?:lasts? longer|duration|length)\b')


def duration_line(n, pl, star, rules):
    """Keep the fit errors and the verdict's own qualification together."""
    name = 'the length of the transit fits this star'
    rule = next((r for r in rules if r.get('rule') == name), None)
    if not rule or not positive(vd.number(pl, 'duration')):
        return ''

    def measured(doc, key):
        value = doc['values'][key]
        if isinstance(value, dict):
            return {k: value[k] for k in ('value', 'err_minus', 'err_plus', 'unit') if k in value}
        return value

    fit = {k: measured(pl, k) for k in ('duration', 'stellar_density_from_transit')
           if vd.number(pl, k) is not None}
    source = f'planet_{n}.json'
    parts = [f'{source} values {json.dumps(fit)}']
    for file, doc in (('star.json', star), (source, pl)):
        if vd.number(doc, 'star_density'):
            parts.append(f"{file} values.star_density {json.dumps(measured(doc, 'star_density'))}")
            break
    parts.append(f"signal {n} {name}: {rule.get('state')} | {rule.get('why')}")
    return ' '.join(parts)


def add(extra, rec, bundle, findings, hits, rows, star, cat, signals, radius):
    """Append only to relevant lookup blocks. Shared evidence and other digests stay stable."""
    if not rec or not signals:
        return
    host = bundle.get('star') or {}
    periods = {n: positive(vd.number(pl, 'period')) for n, (pl, _, _) in signals.items()}
    mass = positive(vd.number(star, 'star_mass'))
    nasa = catalogue = explanation = None
    for f in findings:
        hit = hits.get(f['hash']) or {}
        quote = f.get('quote') or ''
        excerpt = hit.get('shown') or hit.get('excerpt') or ''
        text = quote+' '+(f.get('rule') or '')
        # Notes are single objects. Never parse arbitrary surrounding catalogue
        # rows as measurements of this star.
        source = (f.get('where') or '').split()
        single = bool({'exofop_notes','surveys'} & set(hit.get('sources') or source[:1]))
        note = excerpt if single and excerpt else quote
        lines = extra[f['id']]
        names = [host.get('name'), *(host.get('names') or ())]
        if line := robo_line(hit, names, text+' '+excerpt):
            lines.append(line)
        row = rows.get(f['hash']) or {}
        claim = f.get('says') == 'claimed' or CLAIM.search(text)
        if not claim and f.get('says', 'open') == 'open':
            claim = (CLAIM.search(excerpt) or CLAIM.search(str(row.get('values') or row.get('text') or '')) or
                     re.search(r'(?i)first claimed|then .*claimed|\bvalidation (?:paper|claim)|\bKepler[- ]\d+\b', text))
        if claim:
            if nasa is None:
                ids, _, _ = first_lister.star_ids_from_record(rec, next(iter(signals)))
                tic = str(ids.get('tic') or '')
                nasa = '', ''
                if tic and (not host.get('tic') or tic == str(host['tic'])):
                    data = archive(tic, first_lister.default_shelf())
                    nasa = tuple(archive_line(tic, data, periods, star=s) for s in (False, True))
            if line := nasa[f['signal'] == '*']:
                lines.append(line)
        rv = RV.search(text) or (single and OFFSET.search(note) and RV.search(note))
        if re.search(r'(?i)\b(?:SB2|double[- ]lined|second set of (?:spectral )?lines)\b', quote) and not OFFSET.search(note):
            rv = False
        rotate = ROT.search(text) or 'Prot' in (row.get('columns') or ()) or (single and not rv and ROT.search(note))
        rot_note = note
        if quote and quote in excerpt and re.search(r'\bProt\b', quote) and len(re.findall(r'\bProt\b', excerpt)) == 1:
            rot_note = next((line for line in excerpt.splitlines() if quote in line), note)
        turns = list(rotations(rot_note, row)) if rotate else []
        detections = list(dict.fromkeys((*imaging(note), *table_detections(row, excerpt, names))))
        if detections and catalogue is None:
            catalogue = list(neighbours(rec, cat))
        for n, (pl, fp, rules) in signals.items():
            if f['signal'] not in ('*', n):
                continue
            if DURATION.search(quote) and (line := duration_line(n, pl, star, rules)):
                lines.append(line)
            if rv and (line := velocity_line(n, periods[n], mass, note)):
                lines.append(line)
                gravity = vd.number(star, 'star_logg')
                if gravity is not None and re.search(r'(?i)log\s*\(?g\)?\s*[=:]', note):
                    value = star['values']['star_logg']
                    errors = ''
                    if isinstance(value, dict) and value.get('err_minus') is not None and value.get('err_plus') is not None:
                        errors = f" -{value['err_minus']}/+{value['err_plus']}"
                    lines.append(f'star.json star_logg {gravity:g}{errors} dex; assess separately from velocity')
            if rotate and explanation is None:
                explanation = vd.read(Path(rec)/'explanation.json') or {}
            if rotate and (line := waves_line(n, periods[n], rules if fp else [], turns, explanation)):
                lines.append(line)
            if detections:
                lines.extend(imaging_lines(n, note, detections, catalogue, pl, fp, radius))


@lru_cache(maxsize=1)
def published_tables():
    """Index the transcriptions by publication and unambiguous host identifier."""
    root = Path(__file__).parent
    with (root / 'paper_tables.csv').open(encoding='utf8') as stream:
        tables = list(csv.DictReader(stream))
    index = defaultdict(list)
    with (root / 'paper_rows.csv').open(encoding='utf8') as stream:
        for table, host, line, *cells in csv.reader(stream):
            meta = tables[int(table)]
            columns = meta['header'].split('|')
            if len(columns) != len(cells):
                raise ValueError(f"bad table {table} at {line}")
            for key in (meta['arxiv'], meta['doi']):
                if key:
                    index[key, meta['catalog'], int(host)].append((meta, line, columns, cells))
    return index


def paper_rows(hit, star, opened):
    """Give all published siblings and detections for a host. Never infer a missing row."""
    ids = set()
    for a in hit.get('addresses') or ():
        if a.get('source') in ('paper', 'papers_arxiv'):
            for key in ('id', 'part'):
                ref = (a.get(key) or '').removeprefix('text/').removesuffix('.txt')
                if ref.startswith('arXiv:') or re.fullmatch(r'\d{4}\.\d{4,5}|10\.\d+/.+', ref):
                    ids.add(ref.removeprefix('arXiv:'))
        elif a.get('source') == 'code':
            # Cite the original, not the lossy TEI transcription.
            m = re.search(r'/paper/(\d{4})/(\d{4,5})v\d+\.tei\.xml$', a.get('id', ''))
            if m:
                ids.add(m[1]+'.'+m[2])
    if opened.get('part') == 'J/ApJ/736/19/table2.tsv':
        ids.add('1102.0541')
    if not ids:
        return
    names = [star.get('name'), *(star.get('names') or ())]
    seen = set()
    for cat in ('KOI', 'KIC', 'TIC'):
        hosts = {int(m[1]) for name in names
                 if (m := re.fullmatch(cat+r'[ -]?(\d+)', str(name), re.I))}
        if len(hosts) != 1:
            continue
        host = hosts.pop()
        for ref in sorted(ids):
            for meta, line, header, cells in published_tables().get((ref, cat, host), ()):
                part = 'arXiv:'+meta['arxiv']+'#table'+meta['table']
                if (part, line) in seen:
                    continue
                seen.add((part, line))
                yield dict(source='published_table', part=part, version=meta['sha256'],
                           place=meta['file']+':'+line, columns=header, values=cells)
