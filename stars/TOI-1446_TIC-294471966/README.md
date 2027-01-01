# TOI-1446.01: a statistically validated planet, 2.1 Earth radii, 6.3170 days (TIC 294471966)

> Updated on 2026-12-31: named refereed odds from published vetting tables.

I first published TOI-1446.01 on 2026-12-13 ([10.5281/zenodo.25156201](https://doi.org/10.5281/zenodo.25156201), December 2026). Here I measure it again with one program; it is not a new discovery. TOI-1446.01 is a statistically validated planet around TOI-1446 (KIC 12485507, TIC 294471966), 134 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-1446.01 | 6.31701 | 2.10 | 3.2 % | 0.88 % | 0.44 % | validated |

- TOI-1446.01: first published on 2026-12-13, [10.5281/zenodo.25156201](https://doi.org/10.5281/zenodo.25156201); measured again with the current program. Period 6.31701 days then, 6.31701 days now; radius 2.11 Earth radii then, 2.10 Earth radii now.

![Folded light and single transits of TOI-1446.01, period 6.31701 days](TOI-1446.01_transit.svg)

## Who found it

- In the lists I searched, TOI-1446.01 was first listed by TESS project on 2019-11-14.

Earlier work was searched on 2026-12-13, before the first publication on 2026-12-13 ([10.5281/zenodo.25156201](https://doi.org/10.5281/zenodo.25156201)).

## Why it passes as a planet

- Public TESS light curves show 42 repeating dips of TOI-1446.01 every 6.31701 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.44 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (3.2 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- Giacalone et al. (January 2021, TESS sectors 1 to 26) gave TOI-1446.01 a false-positive probability of 0.12 (limit 0.015) and a nearby one of 0.0213 (limit 0.001). I use 9 newer TESS sectors (12 to 42 transits, signal-to-noise ratio 5.2 to 16.8), pixel images excluding 72 neighbours, and Gaia companion limits.
- TOI-1446.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-1446.01: false-positive probability 0.44 percent, nearby false-positive probability 0 percent, on-target probability 0.9991, signal-to-noise 16.8 sigma (`fpp_01.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-1446_TIC-294471966.json](TOI-1446_TIC-294471966.json).
- Public light-curve file list: [TOI-1446_TIC-294471966_light-curve-files.csv](TOI-1446_TIC-294471966_light-curve-files.csv).
- Folded light and transit tables: [TOI-1446.01_transit_folded_light.csv](TOI-1446.01_transit_folded_light.csv) (the numbers of the picture), [TOI-1446.01_folded-light.csv](TOI-1446.01_folded-light.csv), [TOI-1446.01_transits.csv](TOI-1446.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-1446, KIC 12485507, TIC 294471966, Gaia DR3 and DR4 2088369302991968128, 2MASS J20080033+5121429.
- Alternate spellings: TOI1446, KIC-12485507, KIC12485507, TIC-294471966, TIC294471966.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
