"""The numbers of period_law.json from the table beside this file: python3 learn.py. Needs NumPy and SciPy."""
import gzip, json, math, honest, named
named.named = lambda r: math.nan if r["second"] is None else r["second"]    # in the original the answer of the second program was read from its files
law = honest.learn(json.loads(gzip.decompress(open("periods.json.gz", "rb").read())))
print(json.dumps(law, indent=1))
