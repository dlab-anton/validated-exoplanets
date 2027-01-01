# TOI-1225: 2 statistically validated planets, .01 (13.8964 days), .02 (8.1214 days) (TIC 150428703)

> Updated on 2026-12-31: named refereed odds from published vetting tables.

I first published these 2 planets around TOI-1225 (TIC 150428703), 252 parsecs away one by one in December 2026 (DOIs below). Here I measure them again with one program; nothing here is a new discovery. TOI-1225 (TIC 150428703), 252 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-1225.01 | 13.89644 | 2.35 | 3.7 % | 1.1 % | 0.53 % | validated |
| TOI-1225.02 | 8.12136 | 2.17 | 3.3 % | 1 % | 0.57 % | validated |

- TOI-1225.01: first published on 2026-12-21, [10.5281/zenodo.25489909](https://doi.org/10.5281/zenodo.25489909); measured again with the current program. Period 13.89641 days then, 13.89644 days now; radius 2.53 Earth radii then, 2.35 Earth radii now.
- TOI-1225.02: first published on 2026-12-21, [10.5281/zenodo.25489909](https://doi.org/10.5281/zenodo.25489909); measured again with the current program. Period 8.12136 days then, 8.12136 days now; radius 2.31 Earth radii then, 2.17 Earth radii now.

![Folded light and single transits of TOI-1225.01, period 13.89644 days](TOI-1225.01_transit.svg)

![Folded light and single transits of TOI-1225.02, period 8.12136 days](TOI-1225.02_transit.svg)

## Who found it

- In the lists I searched, TOI-1225.01 was first listed by TESS project on 2019-08-26.
- In the lists I searched, TOI-1225.02 was first listed by TESS project on 2021-07-19.

Earlier work was searched on 2026-12-21, before the first publication on 2026-12-21 ([10.5281/zenodo.25489909](https://doi.org/10.5281/zenodo.25489909)).

## Why these pass as planets

- Public TESS light curves show 67 dips of TOI-1225.01 (13.89644 days) and 104 dips of TOI-1225.02 (8.12136 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.53 percent and 0.57 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .01: with public TRICERATOPS alone it would not pass (3.7 % and 0.89 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- For .02: with public TRICERATOPS alone it would not pass (3.3 % and 0.63 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- Giacalone et al. (January 2021, TESS sectors 1 to 26) gave TOI-1225.01 a false-positive probability of 0.2 (limit 0.015) and a nearby one of 0.0532 (limit 0.001). I use 26 newer TESS sectors (24 to 67 transits, signal-to-noise ratio 4.0 to 14.6), pixel images excluding 24 neighbours, and Gaia companion limits.
- TOI-1225.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out more likely than a planet.
- What I measure for TOI-1225.01: false-positive probability 0.53 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 14.6 sigma (`fpp_01.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-1225_TIC-150428703.json](TOI-1225_TIC-150428703.json).
- Public light-curve file list: [TOI-1225_TIC-150428703_light-curve-files.csv](TOI-1225_TIC-150428703_light-curve-files.csv).
- Folded light and transit tables: [TOI-1225.01_transit_folded_light.csv](TOI-1225.01_transit_folded_light.csv) (the numbers of the picture), [TOI-1225.01_folded-light.csv](TOI-1225.01_folded-light.csv), [TOI-1225.01_transits.csv](TOI-1225.01_transits.csv), [TOI-1225.02_transit_folded_light.csv](TOI-1225.02_transit_folded_light.csv) (the numbers of the picture), [TOI-1225.02_folded-light.csv](TOI-1225.02_folded-light.csv), [TOI-1225.02_transits.csv](TOI-1225.02_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-1225, TIC 150428703, Gaia DR3 and DR4 5284806938171432832, 2MASS J06283997-6435471, WISE J062839.93-643547.1.
- Alternate spellings: TOI1225, TIC-150428703, TIC150428703.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
