# TIC 197831112.91: a statistically validated planet, 2.5 Earth radii, 5.1185 days

TIC 197831112.91 is a statistically validated planet around TIC 197831112, 117 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 197831112.91 | 5.11850 | 2.50 | 3.7 % | 0.95 % | 0.62 % | validated |

![Folded light and single transits of TIC 197831112.91, period 5.11850 days](TIC-197831112.91_transit.svg)

## Who found it

- In the lists I searched, TIC 197831112.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-08.

A search of 43 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 37 repeating dips of TIC 197831112.91 every 5.11850 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.62 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (3.7 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TIC 197831112.91, [Piarrette (2026)](https://zenodo.org/records/24662462): in one sector the light seems to come from a neighbour, and the dip is deeper when more pixels are added up.
- TIC 197831112.91, [Claybrook (2026)](https://zenodo.org/records/25648885): the odds of a false alarm came out above the limit.
- TIC 197831112.91, [Claybrook (2026)](https://zenodo.org/records/25648885): the star is as bright as two equal stars.
- TIC 197831112.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 197831112.91, [ExoFOP user of Tannenbaum Media](https://exofop.ipac.caltech.edu/tess/): the odds of a false alarm lie above the limit, and the star is as bright as two equal stars.
- What I measure for TIC 197831112.91: false-positive probability 0.62 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 12.3 sigma (`fpp_91.json`). All rules hold, also those for the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-197831112.json](TIC-197831112.json).
- Public light-curve file list: [TIC-197831112_light-curve-files.csv](TIC-197831112_light-curve-files.csv).
- Folded light and transit tables: [TIC-197831112.91_transit_folded_light.csv](TIC-197831112.91_transit_folded_light.csv) (the numbers of the picture), [TIC-197831112.91_folded-light.csv](TIC-197831112.91_folded-light.csv), [TIC-197831112.91_transits.csv](TIC-197831112.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 197831112, Gaia DR3 and DR4 4729657951027338112, 2MASS J03370279-5728297, WISE J033702.91-572829.8, APASS 27199910.
- Alternate spellings: TIC-197831112, TIC197831112.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
