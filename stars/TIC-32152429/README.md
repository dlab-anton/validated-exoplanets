# TIC 32152429: 2 statistically validated planets, .01 (3.7491 days), .91 (5.7475 days)

> Updated on 2026-12-29: corrected who first listed the signal.

> Updated on 2026-12-31: says in the noise rule that the signal came from my own search.

> Updated on 2027-01-01: corrected who first listed the signal.

TIC 32152429, 314 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 32152429.01 | 3.74908 | 2.75 | 2.5 % | 0.5 % | 0.3 % | validated |
| TIC 32152429.91 | 5.74749 | 2.35 | 4.4 % | 1.3 % | 0.69 % | validated |

![Folded light and single transits of TIC 32152429.01, period 3.74908 days](TIC-32152429.01_transit.svg)

![Folded light and single transits of TIC 32152429.91, period 5.74749 days](TIC-32152429.91_transit.svg)

## Who found it

- In the lists I searched, TIC 32152429.01 was first listed by Lafarga and co-authors in Zenodo record 19661443, posted on 2026-04-20. On 2026-08-27, the Exoplanet Follow-up Observing Program (ExoFOP) user lafargamagro, from the same group, listed it again.
- In the lists I searched, TIC 32152429.91 was first listed by Lafarga and co-authors in Zenodo record 19661443 on 2026-03-25.

A search of 40 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO and Gemini did not answer on 2026-12-28. AI readers also checked 7 earlier works for this signal, notably [Lafarga et al. 2026 (zenodo:19661442)](https://zenodo.org/records/19661443), [zenodo:24680207](https://zenodo.org/records/25560509;zenodo:25648885), and found no prior validation.

## Why these pass as planets

- Public TESS light curves show 217 dips of TIC 32152429.01 (3.74908 days) and 142 dips of TIC 32152429.91 (5.74749 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.3 percent and 0.69 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- For .01: with public TRICERATOPS alone it would not pass (2.5 % and 1.4 % for a neighbouring star); pixel images that exclude neighbouring stars bring it down.
- For .91: with public TRICERATOPS alone it would not pass (4.4 % and 1.6 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-32152429.json](TIC-32152429.json).
- Public light-curve file list: [TIC-32152429_light-curve-files.csv](TIC-32152429_light-curve-files.csv).
- Folded light and transit tables: [TIC-32152429.01_transit_folded_light.csv](TIC-32152429.01_transit_folded_light.csv) (the numbers of the picture), [TIC-32152429.01_folded-light.csv](TIC-32152429.01_folded-light.csv), [TIC-32152429.01_transits.csv](TIC-32152429.01_transits.csv), [TIC-32152429.91_transit_folded_light.csv](TIC-32152429.91_transit_folded_light.csv) (the numbers of the picture), [TIC-32152429.91_folded-light.csv](TIC-32152429.91_folded-light.csv), [TIC-32152429.91_transits.csv](TIC-32152429.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 32152429, Gaia DR3 and DR4 4666694280223655168, 2MASS J03573945-6859477, WISE J035739.50-685947.4, APASS 32010147.
- Alternate spellings: TIC-32152429, TIC32152429.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
