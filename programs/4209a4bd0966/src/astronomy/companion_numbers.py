"""Companion diagnostics from saved target rows. No lookups or model calls.

A sign asks verdict for the certain-companion odds. A reported number with
no applicable test cannot establish singleness. See SOURCES in the card.
"""
import argparse
from collections import defaultdict
from itertools import combinations
import json
import math
from pathlib import Path
import re
import sys
from statistics import mean, pstdev

sys.path.insert(0,str(Path(__file__).resolve().parent))
import gaia_facts
import seal
import rulebook

BY = "companion numbers"
AMP = "ipd_gof_harmonic_amplitude"
PEAK = "ipd_frac_multi_peak"
RUWE = rulebook.RUWE
SURVEYS = {
    "III/286/catalog": "APOGEE DR17", "III/283/ravedr6": "RAVE DR6",
    "J/MNRAS/506/150/stars": "GALAH DR3", "J/other/PASA/42.51/allstar": "GALAH DR4",
    "V/164/dr5": "LAMOST DR5", "V/156/dr7lrs": "LAMOST DR7",
    "J/ApJS/261/26/table2": "LAMOST Su", "J/ApJS/280/19/table6": "LAMOST Qin",
}


def read(path):
    return json.loads(seal.using(path).read_bytes()) if path.is_file() else {}


def num(x):
    v = gaia_facts._parse_val(x)
    return v if type(v) in (int, float) else None


def belongs(identity, d, release=None):
    """An explicit mismatch wins over position. Never use the cone-search radius."""
    keys = [('source_id', release)] if release else [
        ('GaiaEDR3','dr3'), ('GaiaDR3','dr3'), ('GaiaDR4','dr4'), ('Gaia','dr3'), ('TIC','tic')]
    matched = False
    for key, rel in keys:
        sid = str(d.get(key) or '').strip()
        target = identity.get('tic' if rel=='tic' else f'gaia_{rel}_source_id')
        if sid and target:
            if not sid.isdigit() or sid != str(target):
                return False
            matched = True
    if matched:
        return True
    if release:
        ra, dec, epoch = map(num, (d.get('ra'), d.get('dec'), d.get('ref_epoch')))
    elif 'RA_ICRS' in d:  # GALAH DR3, Gaia DR2 position
        ra, dec, epoch = num(d['RA_ICRS']), num(d.get('DE_ICRS')), 2015.5
    else:
        ra, dec, epoch = num(d.get('RAJ2000',d.get('_RAJ2000'))), num(d.get('DEJ2000',d.get('_DEJ2000'))), 2000
    a,b,t,u,v = (num(identity.get(k)) for k in ('ra_deg','dec_deg','epoch','pmra_mas_yr','pmdec_mas_yr'))
    if None in (ra,dec,epoch,a,b,t) or (epoch != t and None in (u,v)) or abs(dec)>90 or abs(b)>=90:
        return False
    dt = (epoch-t)/3600000
    a += (u or 0)*dt/math.cos(math.radians(b))
    b += (v or 0)*dt
    hav = math.sin(math.radians(dec-b)/2)**2 + math.cos(math.radians(b))*math.cos(math.radians(dec))*math.sin(math.radians(ra-a)/2)**2
    return abs(b)<=90 and hav <= math.sin(math.radians(1.5/3600)/2)**2


def fact(metric, value, sign, why, **extra):
    status = 'not measured' if value is None else 'sign' if sign else 'no sign'
    text = f"{metric}={value}" if value is not None else metric
    return dict(metric=metric, value=value, status=status, line=f"{text} ({status}). {why}", **extra)


def gaia_rows(identity, cat):
    """RUWE of the newest matched release decides: DR4 fits the same star with more epochs.
    The image-shape numbers are told and decide nothing: no published validation takes them
    as a sign of a companion. El-Badry et al. (2021) and Kervella et al. (2022) use them to
    choose clean astrometry."""
    found = []
    for rel in ('dr3','dr4'):
        section = cat.get('gaia_'+rel) or {}
        checked = {}
        for key in ('star','all_source_astrometry'):
            d = section.get(key)
            if isinstance(d,dict) and belongs(identity,d,rel):
                checked[key] = d
        release = gaia_facts._extract_release(checked,rel) or {}
        for key in ('ruwe',AMP,PEAK):
            val = num(release.get('image_shape',{}).get(key))
            if val is not None and (val < 0 or key=='ruwe' and not val or key==PEAK and val>100):
                val = None
            found.append((rel, key, val, release))
    newest = max((rel for rel,key,val,_ in found if key=='ruwe' and val is not None), default=None)
    for rel, key, val, release in found:
        decides = key=='ruwe' and rel==newest
        why = ('No matched measurement' if val is None else
               f'Limit > {RUWE:g} (RAVEN §2.7.2, DR3, retained for DR4)' if decides else
               f'Told only: the RUWE of {newest.upper()} is newer and decides' if key=='ruwe' else
               'Told only: no published validation limit for this number')
        if key==AMP and val is not None:
            phase = num(release.get('image_shape',{}).get('ipd_gof_harmonic_phase'))
            if phase is not None:
                why += f', phase {phase:g} degrees (told only)'
        yield fact(rel.upper()+'.'+key, val, decides and val>RUWE,
                   why, source_id=release.get('source_id'))


def survey_rows(identity, hits):
    groups = defaultdict(list)
    for h in hits:
        name = SURVEYS.get(h.get('id'))
        if not name:
            continue
        d = {k.strip():v.strip() for part in (h.get('text') or '').split(';') if '=' in part
             for k,v in [part.split('=',1)]}
        if isinstance(h.get('data'),dict):
            d.update(h['data'])
        if name=='LAMOST Su' and str(d.get('MRS'))!='0':
            continue  # don't combine low- and medium-resolution velocities
        if belongs(identity,d) and d not in groups[name]:
            groups[name].append(d)
    for name in SURVEYS.values():
        rows = groups[name]
        if name.startswith('LAMOST') or name=='RAVE DR6':
            yield epochs(name, rows)
            continue
        if not rows:
            yield fact(name,None,False,'No matched row')
        for d in rows:
            keys = ('Nvis','HRV','s_HRV','e_HRV','VERR_MED') if name=='APOGEE DR17' else (
                ('RVgalah','RVGaiaDR2') if name=='GALAH DR3' else ('rv_comp_1','e_rv_comp_1','rv_comp_2','e_rv_comp_2'))
            fields = {k:num(d.get(k)) for k in keys if num(d.get(k)) is not None}
            sign = incomplete = False
            why = 'km/s, told only. No verified limit on this comparison'
            if name=='APOGEE DR17':
                n,s,med = (fields.get(k) for k in ('Nvis','s_HRV','VERR_MED'))
                limit,ratio = rulebook.APOGEE_SCATTER
                why = f'km/s, SDSS DR17 requires scatter > {limit:g} and > {ratio:g} × VERR_MED'
                if n is None or n<2 or int(n)!=n or s is None or s<0:
                    why += '. No visit scatter measured'
                    yield fact(name,None,False,format_fields(fields)+'. '+why)
                    continue
                if med is None or med<=0:
                    why += '. VERR_MED unavailable, e_HRV is VERR'
                    if s>limit:
                        incomplete = True
                        why += ', second test unknown, told only'
                else:
                    sign = s>limit and s>ratio*med
                why += '. Few or noisy visits can mislead'
            elif len(fields)==2 and name=='GALAH DR3':
                why += f". Absolute difference {abs(fields['RVgalah']-fields['RVGaiaDR2']):g} km/s"
            yield fact(name,format_fields(fields) or None,sign,why,fields=fields,incomplete=incomplete,
                       auxiliary={k:num(d.get(k)) for k in ('SNR','SNREV','SaFlag')})


def format_fields(fields):
    return ', '.join(f'{k}={v}' for k,v in fields.items())


def epochs(name, rows):
    """Never join different surveys, resolutions, reductions or duplicate visits."""
    observations, ids = {}, {}
    rave = name=='RAVE DR6'
    for d in rows:
        day = d.get('ObsID') if rave else num(d.get('MJD'))
        v,e = (num(d.get(k)) for k in (('HRV','e_HRV') if rave else ('RVel','e_RVel')))
        if day is None or v is None or e is None or e<=0:
            continue
        if day in observations and observations[day]!=(v,e):
            return fact(name,None,False,'Conflicting measurements at one epoch')
        observations[day]=(v,e)
        ids[day] = str(d.get('Gaia') or d.get('LAMOST') or '')
    if not observations:
        return fact(name,None,False,'No matched velocities with uncertainties')
    pairs = list(observations.values())
    values = ', '.join(f'{day} {v} ± {e}' for day,(v,e) in observations.items())
    sign, why = False, 'told only, no applicable variability test'
    if len(pairs)>1:
        span = max(v for v,e in pairs)-min(v for v,e in pairs)
        values += f', range {span:g}'
        if name=='LAMOST Qin':
            scatter = pstdev(v for v,e in pairs)
            err = mean(e for v,e in pairs)
            sign = scatter > rulebook.LK_MRS*err
            why = f'Qin §4.3, scatter {scatter:g} vs {rulebook.LK_MRS:g} × mean error {err:g}. Variability can also be pulsation'
        if rave and all(d.get('P')=='n' and (num(d.get('snr_avg_sparv')) or 0)>=rulebook.RAVE_SNR
                        and num(d.get('Nrep'))==len(pairs) for d in rows):
            z = max(abs(x-y)/math.hypot(a,b) for (x,a),(y,b) in combinations(pairs,2))
            tail = math.erfc(z/math.sqrt(2))/2
            sign = tail < 10**(-rulebook.RAVE_PLOG)
            why = f'Birko §§2–4 Table 1, one-sided tail {tail:g}, p_log > {rulebook.RAVE_PLOG:g}'
    return fact(name,values,sign,'km/s, '+why,epochs=observations,ids=ids)


def measure(folder):
    folder = Path(folder)
    identity = read(folder/'identity.json')
    prior = read(folder/'prior.json') or read(folder/'prior_old.json')
    return [*gaia_rows(identity,read(folder/'catalogues.json')), *survey_rows(identity,prior.get('hits') or [])]


def checks(rows):
    for r in rows:
        sign = r['status']=='sign'
        yield dict(what='star: sign of a companion' if sign else 'star: companion number',
                   state='DIFFERS' if sign else 'NOT DONE' if r['value'] is None else 'OK',
                   saved=None, measured=dict(value=r['value'],err=None,unit=r['metric']) if type(r['value']) in (int,float) else None,
                   why=r['line'], by=BY)


def older_ruwe(rows):
    """Only the older matched Gaia measurement exceeded the limit."""
    values = {r['metric']: r['value'] for r in rows}
    old, new = values.get('DR3.ruwe'), values.get('DR4.ruwe')
    if old is not None and new is not None and new <= RUWE < old:
        return old, new


WIDE_PAIRS, BOUND = "J/MNRAS/506/2269/catalog", .1    # El-Badry et al. (2021), section 3.2: R below 0.1 is about 90 per cent bound or more


def wide_pairs(folder):
    """The stars that the list of El-Badry et al. (2021) pairs with this one, nearest first: dict(arcsec, fainter, chance). A wide pair has its own row in the odds and changes no verdict,
    but the reader has to be told. (31 December 2026: 21 public pages had this row in prior.json, 10 told it.)"""
    folder = Path(folder)
    prior = read(folder/'prior.json') or read(folder/'prior_old.json')
    who, out = str(read(folder/'identity.json').get('gaia_dr3_source_id') or ''), {}
    for hit in prior.get('hits') or []:
        if hit.get('id') != WIDE_PAIRS:
            continue
        row = hit.get('data') or dict(x.split('=',1) for x in str(hit.get('text') or '').split(' ; ') if '=' in x)
        ids = [str(row.get(k) or '').strip() for k in ('Source1','Source2')]
        theta, *mags = (num(row.get(k)) for k in ('theta','Gmag1','Gmag2'))
        if not who or who not in ids or theta is None or None in mags:
            continue
        here = ids.index(who)
        out[ids[1-here]] = dict(arcsec=3600*theta, fainter=mags[1-here]-mags[here], chance=num(row.get('R')))
    return sorted(out.values(), key=lambda x: x['arcsec'])


def pair_words(folder):
    """One sentence for each pair."""
    return [f"A second star {'moves with this one' if p['chance'] is not None and p['chance'] < BOUND else 'may belong to this one'}, {p['arcsec']:.1f} arcsec away and "
            f"{abs(p['fainter']):.1f} mag {'fainter' if p['fainter'] >= 0 else 'brighter'} (El-Badry et al. 2021)" for p in wide_pairs(folder)]


def refresh(folder, star):
    """Earlier records also need the sign even when star.json predates these rules."""
    if not star or not (Path(folder)/'identity.json').is_file():
        return star
    old = [c for c in star.get('checks',[]) if c.get('by')!=BY]
    rows = measure(folder)
    additions = list(checks(rows))
    if pair := older_ruwe(rows):
        dr3, dr4 = pair
        why = (f"RUWE {dr4:.2f} in Gaia DR4, the newest and longest data, which decides. "
               f"The older DR3 gave {dr3:.2f}, above the limit of {RUWE:g}. "
               "There is no other sign in the measurements available")
        old = [dict(c, why=why) if c['what']=='star: signs of a companion' and c['state']=='OK'
               else c for c in old]
    if pairs := pair_words(folder):
        old = [dict(c, why=c['why'].replace('nothing else in the saved rows', 'no sign of a close companion in the saved rows')+'. '+'. '.join(pairs))
               if c['what']=='star: signs of a companion' and c['state']=='OK' and pairs[0] not in c['why'] else c for c in old]
    if any(c['state']=='DIFFERS' for c in additions):
        old = [c for c in old if not (c['what']=='star: signs of a companion' and c['state']=='OK')]
    return dict(star,checks=old+additions)


# A table doubt must be wholly expressible in the vocabulary of that measurement.
# Unknown words, free prose in the quote, human claims and mixed flags stay open.
_COMMON = set("""a an the at above below and or of on in is are as to for with from by it this that
host star stars possible possibly binary binarity second companion companions suggesting indicates
indicating indicator hints hint flags flagged elevated high likely matching candidate measured reports
table row whole unresolved stellar show shows though other false lists values value a possible system
measurements measurement only may indicate tic toi epic day d period days same applies""".split())
_IMAGE = set("""gaia image images shape dr ipd gof harmonic amplitude amp frac multi peak ruwe
based tier because also multiplicity audit blend hosts""".split())
_VELOCITY = set("""two three visits visit over radial velocity velocities scatter apogee dr km s hrv
e x the larger than formal error uncertainty jitter variability rv galah gaia difference offset measures
epochs negative positive lamost away which differs sigma hits hit spectroscopic below shifts together overall""".split())
_EXTRA = re.compile(r'(?i)\b(?:SB[12]|TFOP|overluminous|in.phase|resolved pair|arcsec\w*|separation|'
                    r'photocent\w* orbit|double.lined|CMD|dilution|measured companion|NSS|BIC|neighbou?r)\b')


def only_words(text, vocabulary):
    return set(re.findall('[a-z]+',text.lower())) <= (_COMMON | vocabulary)


def rounded(text, value):
    return value is not None and bool(re.fullmatch(r'[+-]?\d+(?:\.\d+)?',text)) and (
        abs(float(text)-value) <= .5*10**(-len(text.partition('.')[2])))


def answer(f, rows):
    if f.get('says')!='doubted' or f.get('kind') not in ('paper','program'):
        return None
    q,code,where = (str(f.get(k) or '').strip() for k in ('quote','rule','where'))
    # Older findings can carry a second concern outside the quoted measurement.
    legacy = 'why' in f and not f.get('protocol')
    why = str(f.get('why') or '').strip() if legacy else ''
    if (f.get('rule') or '') not in ('','neighbour','companion','ruwe','rv'):
        return None
    if not q or (legacy and not why) or _EXTRA.search(' '.join((q,why,str(f.get('by_whom') or '')))):
        return None
    valid = [r for r in rows if r['value'] is not None]
    gaia = {r['metric']:r for r in valid if r['metric'].startswith('DR')}
    if (f['kind']=='program' and where.lower().startswith(('zenodo_files ', 'skydex_files ', 'git_', 'viz_', 'surveys ', 'code '))
            and code != 'rv' and only_words(why,_IMAGE)):
        shape = r'(?:tier \d+\s*\|\s*)?(?:possibly a binary star\s*[,|]\s*)?(?:"reason":\s*")?shape of the star in gaia images hints at a second star"?\.?'
        if re.fullmatch(shape+r'|gaia image[- ]shape hint',q,re.I) and len(gaia)==6:
            return ' '.join(r['line'] for r in gaia.values())
        if where.startswith('skydex_files ') and 'gaia-dr4-exoplanet-host-companions-ruwe-audit' in where:
            parts = re.split(r'\s*[,|]\s*',q)
            dr4 = [gaia.get('DR4.'+k) for k in ('ruwe',PEAK,AMP)]
            if (len(parts) in (11,12) and re.fullmatch(r'[\w.-]+',parts[0]) and parts[1:4]==['1','1','True']
                    and parts[11:] in ([],['False']) and all(num(t) is not None for t in parts[5:8])
                    and all(r and r['source_id']==parts[4] and rounded(s,r['value']) for s,r in zip(parts[8:11],dr4))):
                return ' '.join(r['line'] for r in gaia.values())
        m = re.fullmatch(r'(?:Gaia )?(DR[34]) (RUWE|ipd_frac_multi_peak|ipd_gof_harmonic_amplitude)\s*[=:]\s*([\d.]+)',q,re.I)
        if m:
            r = gaia.get(m[1].upper()+'.'+m[2].lower())
            if r and num(m[3])==r['value']:
                return r['line']
    if code == 'ruwe' or not only_words(why,_VELOCITY):
        return None
    if where.startswith('surveys '):
        for r in valid:
            name = r['metric']
            if name not in ('APOGEE DR17','GALAH DR3','RAVE DR6') or name.split()[0] not in where.upper():
                continue
            pairs = [part.strip().partition('=') for part in q.split(';')]
            if any(not sep or num(v) is None for k,sep,v in pairs):
                continue
            fields = {k.strip():num(v) for k,_,v in pairs}
            if len(fields)!=len(pairs):
                continue
            if name=='RAVE DR6':
                if fields.keys()=={'HRV','e_HRV'} and (fields['HRV'],fields['e_HRV']) in r['epochs'].values():
                    return r['line']
                continue
            needed = {'Nvis','s_HRV'} if name=='APOGEE DR17' else {'RVgalah','RVGaiaDR2'}
            saved = {**r['fields'],**r['auxiliary']}
            if (not r.get('incomplete') and not fields.get('SaFlag') and needed<=fields.keys()
                    and all(saved.get(k)==v for k,v in fields.items())):
                return r['line']
    if 'lamost' in where.lower() and 'apogee' not in (why or q).lower() and where.startswith(('papers_vizier ', 'paper ')):
        parts = [x.strip() for x in q.split('|')]
        for r in valid:
            if len(r.get('epochs',{}))<2:
                continue
            if r['metric']=='LAMOST Qin' and len(parts)==9 and parts[7:]==['0','0'] and all(num(x) is not None for x in parts):
                day,v,e = map(num,(parts[3],parts[5],parts[6]))
            elif (r['metric']=='LAMOST Su' and len(parts)==7 and re.fullmatch(r'J[\d.+-]+',parts[0])
                  and re.fullmatch('[OBAFGKM][0-9]',parts[4]) and all(num(x) is not None for x in parts[1:4]+parts[5:])):
                day,v,e = map(num,(parts[1],parts[5],parts[6]))
            else:
                continue
            if r['ids'].get(day)==parts[0] and r['epochs'].get(day)==(v,e):
                return r['line']
    return None


def vote(f, rows, previous=None):
    import prior
    if previous:
        if previous.get('by')==prior.JUDGE_IN_PERSON or _EXTRA.search(previous.get('why') or ''):
            return None
        if previous.get('verdict') == prior.JUDGE_WORD_OBSTACLE and (f.get('protocol') or previous.get('protocol') or not f.get('why')):
            return None
    line = answer(f,rows)
    if line:
        return dict(id=f['id'],key=f['key'],by=BY,verdict=prior.JUDGE_WORD_ANSWERED,
                    why=line,quote=f['quote'])


def current(f, recorded, rows, rules):
    """No invented second opinion. Recompute the answer and require the odds where due."""
    fresh = vote(f, rows)
    if not fresh or any(fresh[k] != recorded.get(k) for k in ('key','quote','why','verdict')):
        return False
    return not any(r['status']=='sign' for r in rows) or any(
        r.get('rule')=='the star shows no sign of a companion' and r.get('state')=='HOLDS'
        and r.get('certain_companion') is True for r in rules)


def proposals(doc, rows):
    import prior
    result = {}
    for f in doc.get('findings') or []:
        old,_,legacy = prior._lookup_finding_judgment(doc,f)
        if not legacy and old and old.get('verdict')==prior.JUDGE_WORD_OBSTACLE:
            new = vote(f,rows,old)
            if new:
                result[f['key']] = new
    return result


def main():
    ap = argparse.ArgumentParser(description='List numeric obstacles answered by saved measurements. Read only.')
    ap.add_argument('judges',type=Path)
    ap.add_argument('records',type=Path,nargs='+',help='Directories of records by slug, in lookup order')
    args = ap.parse_args()
    for p in sorted(args.judges.glob('*.judge.json')):
        slug = p.name.split('.')[0]
        rec = next((base/slug for base in args.records if (base/slug/'identity.json').is_file()),None)
        if rec:
            doc = read(p)
            if doc.get('slug')!=slug or not doc.get('findings'):
                continue
            for v in proposals(doc,measure(rec)).values():
                print(slug,v['id'],v['key'],v['why'],sep='\t')


if __name__=='__main__':
    main()
