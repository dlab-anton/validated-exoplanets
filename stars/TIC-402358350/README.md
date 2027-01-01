# TIC 402358350.91: a statistically validated planet, 2.6 Earth radii, 11.7700 days

> Updated on 2026-12-31: corrected what other works say about the signal.

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2026-12-31: corrected what a score of Lafarga et al. (2026) means; I had misread it.

TIC 402358350.91 is a statistically validated planet around TIC 402358350, 117 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 402358350.91 | 11.77002 | 2.62 | 1.7 % | 0.41 % | 0.2 % | validated |

![Folded light and single transits of TIC 402358350.91, period 11.77002 days](TIC-402358350.91_transit.svg)

## Who found it

- In the lists I searched, TIC 402358350.91 was first listed by Martinho and Valizadegan on 2025-12-10 in Zenodo record 17707413, and again by Lafarga and co-authors in Zenodo record 19661443 on 2026-03-25.

A search of 50 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 8 repeating dips of TIC 402358350.91 every 11.77002 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images rule out 449 of 454 nearby stars as the source of the dip. The false-positive probability counts the others.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.2 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Without the pixel-image check, false-positive probabilities rise to 7.5 percent, so TIC 402358350.91 would not pass validation.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (1.7 %); Gaia's limits on unseen companions bring it down.
- One external automated catalogue flagged a signal here as doubtful without settling it.

## What others doubted, and what I found

- TIC 402358350.91, [Claybrook (2026)](https://zenodo.org/records/25648885): the odds of a false alarm came out above the limit.
- TIC 402358350.91, [Claybrook (2026)](https://zenodo.org/records/25648885), [Planet Candidates](https://zenodo.org/records/25737370), [AClaybrook/tess-planet-candidates](https://github.com/AClaybrook/tess-planet-candidates): their automated check gives a 1.535 per cent chance of a false alarm.
- TIC 402358350.91, [Claybrook (2026)](https://zenodo.org/records/25560509): their automated check gives a 1.18 per cent chance of a false alarm.
- TIC 402358350.91, [Lafarga et al. (2026)](https://zenodo.org/records/19661443): they give it a score of 0.999 on a scale where 1 means a planet and 0 a false positive of the kind they did not simulate.
- What I measure for TIC 402358350.91: false-positive probability 0.2 percent, nearby false-positive probability 1.3e-05 percent, on-target probability 0.9545, signal-to-noise 14.8 sigma (`fpp_91.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-402358350.json](TIC-402358350.json).
- Public light-curve file list: [TIC-402358350_light-curve-files.csv](TIC-402358350_light-curve-files.csv).
- Folded light and transit tables: [TIC-402358350.91_transit_folded_light.csv](TIC-402358350.91_transit_folded_light.csv) (the numbers of the picture), [TIC-402358350.91_folded-light.csv](TIC-402358350.91_folded-light.csv), [TIC-402358350.91_transits.csv](TIC-402358350.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 402358350, HD 353367, Gaia DR3 and DR4 4318715445843296256, 2MASS J19403616+1538250, WISE J194036.20+153825.3.
- Alternate spellings: TIC-402358350, TIC402358350, HD-353367, HD353367.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
