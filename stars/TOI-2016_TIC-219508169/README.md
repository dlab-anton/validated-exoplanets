# TOI-2016: 2 statistically validated planets, .01 (6.8161 days), .02 (2.4590 days) (TIC 219508169)

> Updated on 2026-12-31: named refereed odds from published vetting tables.

I first published these 2 planets around TOI-2016 (TIC 219508169), 115 parsecs away one by one in December 2026 (DOIs below). Here I measure them again with one program; nothing here is a new discovery. TOI-2016 (TIC 219508169), 115 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-2016.01 | 6.81611 | 2.81 | 1.4 % | 0.32 % | 0.16 % | validated |
| TOI-2016.02 | 2.45903 | 2.59 | 1.3 % | 0.3 % | 0.17 % | validated |

- TOI-2016.01: first published on 2026-12-12, [10.5281/zenodo.25129186](https://doi.org/10.5281/zenodo.25129186); measured again with the current program. Period 6.81612 days then, 6.81611 days now; radius 2.97 Earth radii then, 2.81 Earth radii now.
- TOI-2016.02: first published on 2026-12-12, [10.5281/zenodo.25129186](https://doi.org/10.5281/zenodo.25129186); measured again with the current program. Period 2.45903 days then, 2.45903 days now; radius 2.76 Earth radii then, 2.59 Earth radii now.

![Folded light and single transits of TOI-2016.01, period 6.81611 days](TOI-2016.01_transit.svg)

![Folded light and single transits of TOI-2016.02, period 2.45903 days](TOI-2016.02_transit.svg)

## Who found it

- In the lists I searched, TOI-2016.01 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user deen on 2020-07-31.
- In the lists I searched, TOI-2016.02 was first listed by TESS project on 2020-06-19.

Earlier work was searched on 2026-12-10, before the first publication on 2026-12-12 ([10.5281/zenodo.25129186](https://doi.org/10.5281/zenodo.25129186)).

## Why these pass as planets

- Public TESS light curves show 18 dips of TOI-2016.01 (6.81611 days) and 49 dips of TOI-2016.02 (2.45903 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.16 percent and 0.17 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- Giacalone et al. (January 2021, TESS sectors 1 to 26) gave TOI-2016.02 a false-positive probability of 0.04 (limit 0.015) and a nearby one of 0.00413 (limit 0.001). I use 4 newer TESS sectors (18 to 49 transits, signal-to-noise ratio 14.3 to 20.0), pixel images excluding 8 neighbours, and Gaia companion limits.
- TOI-2016.02, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-2016.02: false-positive probability 0.17 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 20.0 sigma (`fpp_02.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-2016_TIC-219508169.json](TOI-2016_TIC-219508169.json).
- Public light-curve file list: [TOI-2016_TIC-219508169_light-curve-files.csv](TOI-2016_TIC-219508169_light-curve-files.csv).
- Folded light and transit tables: [TOI-2016.01_transit_folded_light.csv](TOI-2016.01_transit_folded_light.csv) (the numbers of the picture), [TOI-2016.01_folded-light.csv](TOI-2016.01_folded-light.csv), [TOI-2016.01_transits.csv](TOI-2016.01_transits.csv), [TOI-2016.02_transit_folded_light.csv](TOI-2016.02_transit_folded_light.csv) (the numbers of the picture), [TOI-2016.02_folded-light.csv](TOI-2016.02_folded-light.csv), [TOI-2016.02_transits.csv](TOI-2016.02_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-2016, TIC 219508169, Gaia DR3 and DR4 1381401262105578624, 2MASS J16271141+4241149, WISE J162711.36+424115.6.
- Alternate spellings: TOI2016, TIC-219508169, TIC219508169.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
