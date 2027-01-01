# TOI-7665: 2 statistically validated planets, .01 (24.3031 days), .02 (9.0270 days) (TIC 182992572)

I first published these 2 planets around TOI-7665 (TIC 182992572), 65 parsecs away one by one in December 2026 (DOIs below). Here I measure them again with one program; nothing here is a new discovery. TOI-7665 (TIC 182992572), 65 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-7665.01 | 24.30306 | 2.29 | 2.4 % | 0.39 % | 0.28 % | validated |
| TOI-7665.02 | 9.02701 | 1.45 | 5.7 % | 1 % | 0.66 % | validated |

- TOI-7665.01: first published on 2026-12-12, [10.5281/zenodo.25126686](https://doi.org/10.5281/zenodo.25126686); measured again with the current program. Period 24.30305 days then, 24.30306 days now; radius 2.31 Earth radii then, 2.29 Earth radii now.
- TOI-7665.02: first published on 2026-12-12, [10.5281/zenodo.25126686](https://doi.org/10.5281/zenodo.25126686); measured again with the current program. Period 9.02701 days then, 9.02701 days now; radius 1.42 Earth radii then, 1.45 Earth radii now.

![Folded light and single transits of TOI-7665.01, period 24.30306 days](TOI-7665.01_transit.svg)

![Folded light and single transits of TOI-7665.02, period 9.02701 days](TOI-7665.02_transit.svg)

## Who found it

- In the lists I searched, TOI-7665.01 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user tuson on 2023-03-02.
- In the lists I searched, TOI-7665.02 was first listed by TESS project on 2026-01-15.

Earlier work was searched on 2026-12-12, before the first publication on 2026-12-12 ([10.5281/zenodo.25126686](https://doi.org/10.5281/zenodo.25126686)).

## Why these pass as planets

- Public TESS light curves show 7 dips of TOI-7665.01 (24.30306 days) and 19 dips of TOI-7665.02 (9.02701 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.28 percent and 0.66 percent. All 22 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- For .01: with public TRICERATOPS alone it would not pass (2.4 % and 0.19 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- For .02: with public TRICERATOPS alone it would not pass (5.7 % and 0.47 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-7665.02, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-7665.02: false-positive probability 0.66 percent, nearby false-positive probability 1.9e-47 percent, on-target probability 0.9998, signal-to-noise 13.8 sigma (`fpp_02.json`). All rules hold, also those for the odds.
- TOI-7665.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-7665.01: false-positive probability 0.28 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 18.9 sigma (`fpp_01.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-7665_TIC-182992572.json](TOI-7665_TIC-182992572.json).
- Public light-curve file list: [TOI-7665_TIC-182992572_light-curve-files.csv](TOI-7665_TIC-182992572_light-curve-files.csv).
- Folded light and transit tables: [TOI-7665.01_transit_folded_light.csv](TOI-7665.01_transit_folded_light.csv) (the numbers of the picture), [TOI-7665.01_folded-light.csv](TOI-7665.01_folded-light.csv), [TOI-7665.01_transits.csv](TOI-7665.01_transits.csv), [TOI-7665.02_transit_folded_light.csv](TOI-7665.02_transit_folded_light.csv) (the numbers of the picture), [TOI-7665.02_folded-light.csv](TOI-7665.02_folded-light.csv), [TOI-7665.02_transits.csv](TOI-7665.02_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-7665, TIC 182992572, Gaia DR3 and DR4 5539580687319404288, 2MASS J08183842-4037072, WISE J081838.35-403707.4.
- Alternate spellings: TOI7665, TIC-182992572, TIC182992572.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
