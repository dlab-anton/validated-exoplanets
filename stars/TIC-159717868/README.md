# TIC 159717868.92: a statistically validated planet, 1.4 Earth radii, 2.1279 days

TIC 159717868.92 is a statistically validated planet around TIC 159717868 (KIC 7361434), 110 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 159717868.92 | 2.12792 | 1.38 | 8.4 % | 2.4 % | 1.3 % | validated |

![Folded light and single transits of TIC 159717868.92, period 2.12792 days](TIC-159717868.92_transit.svg)

## Who found it

- In the lists I searched, TIC 159717868.92 was first listed by Lafarga and co-authors in Zenodo record 19661443 on 2026-03-25.

A search of 53 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 100 repeating dips of TIC 159717868.92 every 2.12792 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1.3 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (8.4 % and 0.13 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- TIC 159717868.92 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- TIC 159717868.92, [Drack (2026)](https://doi.org/10.5281/zenodo.24286829), [Claybrook (2026)](https://zenodo.org/records/25648885): the odds of a false alarm came out above the limit.
- TIC 159717868.92, [Claybrook (2026)](https://zenodo.org/records/25648885): a pair of stars that eclipse each other lies 18 arcseconds away.
- What I measure for TIC 159717868.92: false-positive probability 1.3 percent, nearby false-positive probability 0 percent, on-target probability 0.9999, signal-to-noise 13.4 sigma (`fpp_92.json`). All rules hold, also those for the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-159717868.json](TIC-159717868.json).
- Public light-curve file list: [TIC-159717868_light-curve-files.csv](TIC-159717868_light-curve-files.csv).
- Folded light and transit tables: [TIC-159717868.92_transit_folded_light.csv](TIC-159717868.92_transit_folded_light.csv) (the numbers of the picture), [TIC-159717868.92_folded-light.csv](TIC-159717868.92_folded-light.csv), [TIC-159717868.92_transits.csv](TIC-159717868.92_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 159717868, KIC 7361434, Gaia DR3 and DR4 2125993800616327424, 2MASS J19252591+4257093, WISE J192525.86+425708.6.
- Alternate spellings: TIC-159717868, TIC159717868, KIC-7361434, KIC7361434.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
