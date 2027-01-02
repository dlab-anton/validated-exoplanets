"""Service probes, waiting stars and outage episodes for the existing asks queue."""
import argparse
import datetime
import hashlib
import json
import re
import time
import urllib.parse

import archives
import asks
import source_routes as routes

STATUS = 'https://gaia.esac.esa.int/gaiastatus/'


def controls():
    """TOI-1056. Values from its public identity, catalogues, file list and FITS header."""
    source = '6357011163877476096'
    tic = '421894914'
    def expect(text):
        return lambda body: None if text.encode() in body else f'missing control value {text}'
    def gaia(body):
        return None if any(r.get('source_id') == source and r.get('parallax') == '5.9250655453082715'
                           for r in archives.rows_(body.decode())) else 'wrong Gaia source or parallax'
    def fits(body):
        return None if body.startswith(b'SIMPLE') and source.encode() in body and len(body)%2880 == 0 else 'wrong FITS control'
    def infrared(body):
        return None if any(r.get('2MASS') == '22370201-7655030' and r.get('Jmag') == '9.211'
                           for r in archives.tsv(body.decode())) else 'wrong 2MASS control'
    def catalog(body):
        return None if any(str(r.get('ID')) == tic and str(r.get('Tmag')) == '9.6663'
                           for r in json.loads(body)['data']) else 'wrong TIC control'
    small = f'SELECT source_id, parallax FROM gaiadr4.gaia_source WHERE source_id={source}'
    join = ('SELECT g.source_id, g.parallax FROM gaiadr4.gaia_source AS g JOIN '
            'gaiadr4.all_source_astrometry AS a ON g.source_id=a.source_id WHERE g.source_id='+source)
    cone = ('SELECT source_id, parallax FROM gaiadr4.gaia_source WHERE '
            '1=CONTAINS(POINT(ra,dec),CIRCLE(339.2587268,-76.9176162,0.001))')
    for host,path in routes.TAP.items():
        for sql in (small, join, cone):
            yield dict(archives.question('https://'+host+path+'/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&QUERY={q}', q=sql), check=gaia)
    import speeds
    yield dict(url=speeds.ADDRESS.format(id=source).replace('EPOCH_PARAMETERS_RVS_SINGLE','EPOCH_ASTROMETRY').replace('FORMAT=csv','FORMAT=fits'),check=fits)
    for host in routes.VIZ:
        yield dict(url=f'https://{host}/viz-bin/asu-tsv?-source=II/246/out&-c=339.2587268-76.9176162&-c.rs=5&-out=2MASS,Jmag,Kmag',
                   tables=['II/246/out'], check=infrared)
    for host in routes.SIM:
        sql = "SELECT i.id, b.main_id FROM ident AS i JOIN basic AS b ON b.oid=i.oidref WHERE i.id='TIC "+tic+"'"
        yield dict(archives.question('https://'+host+'/simbad/sim-tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&QUERY={q}', q=sql),
                   check=lambda b: None if any(r.get('id')=='TIC '+tic for r in archives.rows_(b.decode())) else 'missing identifier')
    yield dict(url='https://cds.unistra.fr/cgi-bin/nph-sesame/-oxpFI/S?TIC%20'+tic,
               check=lambda b: expect('TIC '+tic)(b) or expect('</Sesame>')(b))
    product = 'mast:TESS/product/tess2020186164531-s0027-0000000421894914-0189-s_lc.fits'
    sha = '05d88483607018159613f297b1e93f6cff4ffd13029bb2ca40258985bfed4b9c'
    def lightcurve(body):
        return None if hashlib.sha256(body).hexdigest()==sha else 'wrong TESS file digest'
    yield dict(url='https://mast.stsci.edu/api/v0.1/Download/file?uri='+product,check=lightcurve)
    if archives.verified_copy(product):
        yield dict(url=archives.verified_copy(product),check=lightcurve)
    for service, params in [('Mast.Catalogs.Filtered.Tic',dict(columns='*',filters=[dict(paramName='ID',values=[tic])])),
                            ('Mast.Catalogs.Tic.Cone',dict(ra=339.2587268,dec=-76.9176162,radius=5/3600))]:
        yield dict(archives.question(archives.MAST,q=json.dumps(dict(service=service,format='json',pagesize=10,page=1,params=params))),check=catalog)
    yield dict(archives.question(archives.NEA,q='select toi,tid from toi where tid='+tic),
               check=lambda b: None if any(r.get('tid')==tic and r.get('toi','').startswith('1056.') for r in archives.rows_(b.decode())) else 'wrong TOI')
    yield dict(url='https://exofop.ipac.caltech.edu/tess/target.php?id='+tic+'&json',
               check=lambda b: None if str(json.loads(b)['basic_info']['tic_id'])==tic else 'wrong ExoFOP control')

    # The same public control and title as prior's optional NTRS source.
    def ntrs(body):
        data = json.loads(body)
        if not any("spitzer confirms toi-700 d" in (r.get("title") or "").lower()
                   for r in data["results"]):
            return "missing NTRS control"
    yield dict(url="https://ntrs.nasa.gov/api/citations/search?page.size=100&q=%22TOI-700%22%7C%22TIC%20150428135%22",
               check=ntrs)
    yield from other_controls()


def other_controls():
    """Services with a different query shape on an already monitored site."""
    tic = '421894914'
    for host in routes.VIZ:
        if host == routes.CHINA:
            continue  # no comparison for identifier lookups
        url = f'https://{host}/viz-bin/asu-tsv?-source=II/246/out&2MASS=22370201-7655030&-out=2MASS,Jmag,Kmag'
        yield dict(url=url,tables=['II/246/out'],check=lambda b: None if any(
            r.get('2MASS')=='22370201-7655030' and r.get('Jmag')=='9.211'
            for r in archives.tsv(b.decode())) else 'wrong 2MASS entry')
    for host in routes.VIZ:
        if host not in routes.ACCEPTED['sesame']:
            continue
        yield dict(url='https://'+host+'/viz-bin/nph-sesame/-oxpFI/S?TIC%20'+tic,
                   check=lambda b: None if b'</Sesame>' in b and b'22370201-7655030' in b else 'wrong Sesame object')
    for query in ['query id TIC '+tic,'query coo 339.2587268 -76.9176162 radius=5s']:
        script = 'output console=off\noutput script=off\nformat object "OBJ|%IDLIST(;)|END"\n'+query+'\n'
        yield dict(url='https://simbad.idia.ac.za/simbad/sim-script', how='post',
                   data=urllib.parse.urlencode(dict(script=script)),
                   check=lambda b: None if b'::data::' in b and b'22370201-7655030' in b else 'wrong SIMBAD object')
    yield dict(url='https://exofop.ipac.caltech.edu/tess/gototicid.php?json&target=TOI-1056',
               check=lambda b: None if str(json.loads(b)['TIC'])==tic else 'wrong TIC')


def due(db, key, now):
    """Claim the probe before I/O. Failures, restarts and concurrent pollers share this clock."""
    if not db.host_can_ask(key,now,probe=True)[0]:
        return False
    with db._tx() as c:
        c.execute('INSERT OR IGNORE INTO services(key) VALUES(?)',(key,))
        s = c.execute('SELECT s.*,h.last_ok FROM services s JOIN hosts h ON h.host=s.key WHERE key=?',(key,)).fetchone()
        interval = 900 if s['state']=='down' else 3600
        if any(t is not None and now-t<interval for t in (s['last_probe'],s['last_ok'])):
            return False
        c.execute('UPDATE services SET last_probe=? WHERE key=?',(now,key))
        return True


def probe(db, send=archives.send_, questions=None, now_fn=time.time, hints=True, active=False):
    checked = []
    for ask in controls() if questions is None else questions:
        key = routes.service(ask)
        if key == "ntrs.nasa.gov|lookup" and not db.conn().execute(
                "SELECT 1 FROM services WHERE key=? AND state='down'", (key,)).fetchone():
            continue  # optional source, only probe for recovery
        if active and not db.conn().execute('SELECT 1 FROM services WHERE key=? UNION SELECT 1 FROM asks WHERE service=? LIMIT 1',(key,key)).fetchone():
            continue
        if not due(db,key,now_fn()):
            continue
        checked.append(key)
        asks.execute_one(db,dict(ask,no_copies=True,canary=True,tries=1,timeout=45),send=send,check_online=False,now_fn=now_fn)
    if hints and any(k.startswith(routes.ESA+'|') for k in checked):
        now = now_fn()
        with db._tx() as c:
            changed = c.execute("UPDATE services SET hint_at=? WHERE key LIKE ? AND (hint_at IS NULL OR hint_at<=?)",
                                (now,routes.ESA+'|%',now-3600)).rowcount
        if changed:
            try:
                code,_,_,body = send(STATUS,None,15,'get')
                page = re.sub(r'(?is)<(style|script).*?</\1>', '', body.decode(errors='replace'))
                hint = f'HTTP {code} '+ ' '.join(re.sub('<[^>]+>', ' ',page).split())[:160]
            except OSError as exc:
                hint = str(exc)[:160]
            db.conn().execute("UPDATE services SET hint=?,hint_at=? WHERE key LIKE ?",(hint,now,routes.ESA+'|%'))
    return checked


def rows(db, now=None):
    now = time.time() if now is None else now
    c = db.conn()
    services = {r['key']:dict(r) for r in c.execute("""SELECT s.*,h.last_err_msg,h.backoff_until
                      FROM services s LEFT JOIN hosts h ON s.key=h.host""")}
    required = {}
    for r in c.execute("""SELECT service,star_slug,must,ask_json,next_try_at FROM asks
                          WHERE state IN ('pending','claimed') OR (state='failed' AND must=1)"""):
        key = r['service']
        item = services.setdefault(key,dict(key=key,state='unknown'))
        item['waiting'] = item.get('waiting',0)+1
        if not r['must'] or r['star_slug'].startswith('__control__:'):
            continue
        required.setdefault(r['star_slug'],set()).add(key)
        ask = asks._deserialize_ask(r['ask_json'])
        mirror = next((asks.host_of(v) for v in routes.variants(ask)
                       if v is not ask and db.host_can_ask(routes.service(v),now)[0]),None)
        if not mirror:
            item['blocked'] = item.get('blocked',0)+1
        item['next'] = min(item.get('next',float('inf')),max(r['next_try_at'],item.get('backoff_until') or 0,
                                                             item.get('limited_until') or 0))
    for keys in required.values():
        if len(keys)==1:
            item = services[next(iter(keys))]
            item['only'] = item.get('only',0)+1
    return sorted(services.values(),key=lambda s:s['key'])


def notify(db, now=None):
    now = time.time() if now is None else now
    if not db.conn().execute("SELECT 1 FROM services WHERE state='down' AND alerted IS NULL AND since<=? LIMIT 1",
                             (now-1800,)).fetchone():
        return
    for row in rows(db,now):
        if row['state']!='down' or not row.get('blocked') or now-row['since']<1800:
            continue
        key = row['key']
        with db._tx() as c:
            if c.execute("UPDATE services SET alerted=since WHERE key=? AND state='down' AND since=? AND alerted IS NULL",
                         (key,row['since'])).rowcount:
                text = f"{key} down, {row['blocked']} required questions without a mirror. {row['last_err_msg'] or ''}"
                c.execute("INSERT OR IGNORE INTO source_messages(service,since,at,recovered,sentence) VALUES(?,?,?,0,?)",
                          (key,row['since'],now,text))


def stamp(t):
    return datetime.datetime.fromtimestamp(t,datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ') if t else '-'


def table(db,now=None):
    now = time.time() if now is None else now
    out = ['source\tservice\tstate\tsince UTC\twaiting\tonly stars\tmirror\tnext try UTC\tlast error\tstatus hint']
    entries = {r['key']:r for r in rows(db,now)}
    for control in controls():
        key = routes.service(control)
        entries.setdefault(key,dict(key=key,state='unknown'))
    for key, r in sorted(entries.items()):
        host,kind = r['key'].split('|',1)
        retry = r.get('next') or r.get('backoff_until') or 0
        if not r.get('waiting') and r.get('last_probe'):
            retry = max(retry,r['last_probe']+(900 if r['state']=='down' else 3600))
        fields = [host,kind,r['state'],stamp(r.get('since')),r.get('waiting',0),r.get('only',0),r.get('mirror') or 'none',
                  stamp(retry) if retry>now else '-', r.get('last_err_msg') or '-', r.get('hint') or '-']
        out.append('\t'.join(' '.join(str(v).split()) for v in fields))
    return '\n'.join(out)


def main(argv):
    p = argparse.ArgumentParser(prog='tools/ask sources')
    p.add_argument('--check',action='store_true',help='run due public controls')
    p.add_argument('--db',help='asks directory')
    args = p.parse_args(argv)
    db = asks.AsksDB(args.db)
    try:
        if args.check:
            probe(db)
            notify(db)
        print(table(db))
    finally:
        db.close()
    return 0
