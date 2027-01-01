# TIC 262592239.01: a statistically validated planet, 6.9 Earth radii, 4.5740 days

> Updated on 2026-12-31: checked candidate listings, known planets and dip descriptions.

TIC 262592239.01 is a statistically validated planet around TIC 262592239 (EPIC 246498455), 383 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 262592239.01 | 4.57398 | 6.87 | 1.9 % | 0.77 % | 0.53 % | validated |

![Folded light and single transits of TIC 262592239.01, period 4.57398 days](TIC-262592239.01_transit.svg)

## Who found it

- In the lists I searched, TIC 262592239.01 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user rrodrigues on 2023-04-04.

A search of 49 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28. AI readers also checked 3 earlier works for this signal, notably [Lafarga et al. 2026 (zenodo:19661442)](https://zenodo.org/records/19661443), and found no prior validation.

## Why it passes as a planet

- Public TESS light curves show 12 repeating dips of TIC 262592239.01 every 4.57398 days. One dip of TIC 262592239.01, on barycentric Julian day 2460828.05, reads 8,160 ± 908 parts per million where the others give 4,214. Something else may overlap it, or the dip may be missing.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.53 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (1.9 % and 0.16 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-262592239.json](TIC-262592239.json).
- Public light-curve file list: [TIC-262592239_light-curve-files.csv](TIC-262592239_light-curve-files.csv).
- Folded light and transit tables: [TIC-262592239.01_transit_folded_light.csv](TIC-262592239.01_transit_folded_light.csv) (the numbers of the picture), [TIC-262592239.01_folded-light.csv](TIC-262592239.01_folded-light.csv), [TIC-262592239.01_transits.csv](TIC-262592239.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 262592239, EPIC 246498455, Gaia DR3 and DR4 2657651137708812288, 2MASS J23134282+0202285, WISE J231342.83+020228.3.
- Alternate spellings: TIC-262592239, TIC262592239, EPIC-246498455, EPIC246498455.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
