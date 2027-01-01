# TIC 220555302.91: a statistically validated planet, 3.8 Earth radii, 25.1767 days

> Updated on 2026-12-31: says in the noise rule that the signal came from my own search.

I first published TIC 220555302.91 on 2026-12-12 ([10.5281/zenodo.25111235](https://doi.org/10.5281/zenodo.25111235), December 2026). Here I measure it again with one program; it is not a new discovery. TIC 220555302.91 is a statistically validated planet around TIC 220555302, 303 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 220555302.91 | 25.17666 | 3.77 | 1.7 % | 0.85 % | 0.53 % | validated |

- TIC 220555302.91: first published on 2026-12-12, [10.5281/zenodo.25111235](https://doi.org/10.5281/zenodo.25111235); measured again with the current program. Period 25.17660 days then, 25.17666 days now; radius 3.73 Earth radii then, 3.77 Earth radii now.

![Folded light and single transits of TIC 220555302.91, period 25.17666 days](TIC-220555302.91_transit.svg)

## Who found it

- In the lists I searched, TIC 220555302.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-08.

Earlier work was searched on 2026-12-12, before the first publication on 2026-12-12 ([10.5281/zenodo.25111235](https://doi.org/10.5281/zenodo.25111235)).

## Why it passes as a planet

- Public TESS light curves show 8 repeating dips of TIC 220555302.91 every 25.17666 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.53 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (1.7 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- For TIC 220555302.91, [Zenodo 23297362](https://zenodo.org/records/23297362) (2026-10-10) noted: an automated full-frame table rejected it for a 17.6 sigma dip at phase 0.5. My full-frame light curves show no phase 0.5 dip (82 parts per million, null chance 63.5 percent) and 1.6 sigma odd-even.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-220555302.json](TIC-220555302.json).
- Public light-curve file list: [TIC-220555302_light-curve-files.csv](TIC-220555302_light-curve-files.csv).
- Folded light and transit tables: [TIC-220555302.91_transit_folded_light.csv](TIC-220555302.91_transit_folded_light.csv) (the numbers of the picture), [TIC-220555302.91_folded-light.csv](TIC-220555302.91_folded-light.csv), [TIC-220555302.91_transits.csv](TIC-220555302.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 220555302, Gaia DR3 and DR4 4721743528891396992, 2MASS J02553736-6235086, WISE J025537.36-623508.8, APASS 29777930.
- Alternate spellings: TIC-220555302, TIC220555302.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
