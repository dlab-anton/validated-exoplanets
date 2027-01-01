# TIC 18942729.02: a statistically validated planet, 3.0 Earth radii, 23.1110 days

> Updated on 2026-12-30: added known planets from NASA Exoplanet Archive.

> Updated on 2026-12-31: added known planets from NASA Exoplanet Archive.

> Updated on 2027-01-01: corrected who first listed the signal.

TIC 18942729.02 is a statistically validated planet around TIC 18942729, 115 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 18942729.02 | 23.11098 | 2.96 | 2.5 % | 0.41 % | 0.25 % | validated |

![Folded light and single transits of TIC 18942729.02, period 23.11098 days](TIC-18942729.02_transit.svg)

## Who found it

- In the lists I searched, TIC 18942729.02 was first listed by Lafarga and co-authors in arXiv:2603.22597 on 2026-03-23 (UTC); newly validated here. Also listed by the Exoplanet Follow-up Observing Program (ExoFOP) user lafargamagro (community candidate), 2026-08-27 (UTC).

Another planet of this star is already known: TIC 18942729 b, 1.00 days (Lafarga et al. 2026).

A search of 49 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28. AI readers also checked 23 earlier works for this signal, notably [arxiv:2603.22597](https://arxiv.org/abs/2603.22597), and found no prior validation.

## Why it passes as a planet

- Public TESS light curves show 5 repeating dips of TIC 18942729.02 every 23.11098 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.25 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- The Extrasolar Planets Encyclopaedia lists TIC 18942729 c in its planet table. The paper it cites (Lafarga et al. 2026, arXiv:2603.22597, Section 4.5) keeps it out of its validated sample.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.5 % and 1.1 % for a neighbouring star); pixel images that exclude neighbouring stars bring it down.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-18942729.json](TIC-18942729.json).
- Public light-curve file list: [TIC-18942729_light-curve-files.csv](TIC-18942729_light-curve-files.csv).
- Folded light and transit tables: [TIC-18942729.02_transit_folded_light.csv](TIC-18942729.02_transit_folded_light.csv) (the numbers of the picture), [TIC-18942729.02_folded-light.csv](TIC-18942729.02_folded-light.csv), [TIC-18942729.02_transits.csv](TIC-18942729.02_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 18942729, Gaia DR3 and DR4 667224857358269696, 2MASS J07565149+1640396, WISE J075651.58+164038.4, APASS 43527502.
- Alternate spellings: TIC-18942729, TIC18942729.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: corrected who first listed the signal; said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
