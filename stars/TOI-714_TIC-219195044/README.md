# TOI-714: 2 statistically validated planets, .01 (4.3239 days), .02 (10.1776 days) (TIC 219195044)

> Updated on 2026-12-31: named refereed odds from published vetting tables.

I first published these 2 planets around TOI-714 (TIC 219195044), 54 parsecs away one by one in December 2026 (DOIs below). Here I measure them again with one program; nothing here is a new discovery. TOI-714 (TIC 219195044), 54 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-714.01 | 4.32393 | 1.46 | 5 % | 0.69 % | 0.51 % | validated |
| TOI-714.02 | 10.17757 | 1.54 | 5.8 % | 0.86 % | 0.72 % | validated |

- TOI-714.01: first published on 2026-12-21, [10.5281/zenodo.25489286](https://doi.org/10.5281/zenodo.25489286); measured again with the current program. Period 4.32393 days then, 4.32393 days now; radius 1.52 Earth radii then, 1.46 Earth radii now.
- TOI-714.02: first published on 2026-12-21, [10.5281/zenodo.25489286](https://doi.org/10.5281/zenodo.25489286); measured again with the current program. Period 10.17757 days then, 10.17757 days now; radius 1.57 Earth radii then, 1.54 Earth radii now.

![Folded light and single transits of TOI-714.01, period 4.32393 days](TOI-714.01_transit.svg)

![Folded light and single transits of TOI-714.02, period 10.17757 days](TOI-714.02_transit.svg)

## Who found it

- In the lists I searched, TOI-714.01 was first listed by TESS project on 2019-05-24.
- In the lists I searched, TOI-714.02 was first listed by TESS project on 2019-05-24.

Earlier work was searched on 2026-12-21, before the first publication on 2026-12-21 ([10.5281/zenodo.25489286](https://doi.org/10.5281/zenodo.25489286)).

## Why these pass as planets

- Public TESS light curves show 126 dips of TOI-714.01 (4.32393 days) and 56 dips of TOI-714.02 (10.17757 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.51 percent and 0.72 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .01: with public TRICERATOPS alone it would not pass (5 %); Gaia's limits on unseen companions bring it down.
- For .02: with public TRICERATOPS alone it would not pass (5.8 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- Giacalone et al. (January 2021, TESS sectors 1 to 26) gave TOI-714.01 a false-positive probability of 0.19 (limit 0.015) and a nearby one of 0.00873 (limit 0.001). I use 20 newer TESS sectors (39 to 126 transits, signal-to-noise ratio 8.4 to 25.6), pixel images excluding 9 neighbours, and Gaia companion limits.
- Giacalone et al. (January 2021, TESS sectors 1 to 26) gave TOI-714.02 a false-positive probability of 0.16 (limit 0.015) and a nearby one of 0.00515 (limit 0.001). I use 20 newer TESS sectors (16 to 56 transits, signal-to-noise ratio 5.7 to 20.4), pixel images excluding 9 neighbours, and Gaia companion limits.
- TOI-714.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-714.01: false-positive probability 0.51 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 25.6 sigma (`fpp_01.json`). All rules hold, also those for the odds.
- TOI-714.02, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-714.02: false-positive probability 0.72 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 20.4 sigma (`fpp_02.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-714_TIC-219195044.json](TOI-714_TIC-219195044.json).
- Public light-curve file list: [TOI-714_TIC-219195044_light-curve-files.csv](TOI-714_TIC-219195044_light-curve-files.csv).
- Folded light and transit tables: [TOI-714.01_transit_folded_light.csv](TOI-714.01_transit_folded_light.csv) (the numbers of the picture), [TOI-714.01_folded-light.csv](TOI-714.01_folded-light.csv), [TOI-714.01_transits.csv](TOI-714.01_transits.csv), [TOI-714.02_transit_folded_light.csv](TOI-714.02_transit_folded_light.csv) (the numbers of the picture), [TOI-714.02_folded-light.csv](TOI-714.02_folded-light.csv), [TOI-714.02_transits.csv](TOI-714.02_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-714, TIC 219195044, Gaia DR3 and DR4 5500474185452572032, 2MASS J06093401-5349245, WISE J060934.12-534923.4.
- Alternate spellings: TOI714, TIC-219195044, TIC219195044.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
