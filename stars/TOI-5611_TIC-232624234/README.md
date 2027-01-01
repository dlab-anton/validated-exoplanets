# TOI-5611: 2 statistically validated planets, .01 (11.3630 days), .02 (26.7165 days) (TIC 232624234)

I first published these 2 planets around TOI-5611 (TIC 232624234), 191 parsecs away one by one in December 2026 (DOIs below). Here I measure them again with one program; nothing here is a new discovery. TOI-5611 (TIC 232624234), 191 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-5611.01 | 11.36300 | 2.26 | 2.4 % | 0.79 % | 0.4 % | validated |
| TOI-5611.02 | 26.71655 | 2.82 | 1.2 % | 0.38 % | 0.19 % | validated |

- TOI-5611.01: first published on 2026-12-13, [10.5281/zenodo.25169726](https://doi.org/10.5281/zenodo.25169726); measured again with the current program. Period 11.36301 days then, 11.36300 days now; radius 2.31 Earth radii then, 2.26 Earth radii now.
- TOI-5611.02: first published on 2026-12-13, [10.5281/zenodo.25169726](https://doi.org/10.5281/zenodo.25169726); measured again with the current program. Period 26.71643 days then, 26.71655 days now; radius 2.75 Earth radii then, 2.82 Earth radii now.

![Folded light and single transits of TOI-5611.01, period 11.36300 days](TOI-5611.01_transit.svg)

![Folded light and single transits of TOI-5611.02, period 26.71655 days](TOI-5611.02_transit.svg)

## Who found it

- In the lists I searched, TOI-5611.01 was first listed by TESS project on 2022-05-17.
- In the lists I searched, TOI-5611.02 was first listed by TESS project on 2023-06-15.

Earlier work was searched on 2026-12-12, before the first publication on 2026-12-13 ([10.5281/zenodo.25169726](https://doi.org/10.5281/zenodo.25169726)).

## Why these pass as planets

- Public TESS light curves show 74 dips of TOI-5611.01 (11.36300 days) and 34 dips of TOI-5611.02 (26.71655 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.4 percent and 0.19 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .01: with public TRICERATOPS alone it would not pass (2.4 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-5611.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-5611.01: false-positive probability 0.4 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 18.2 sigma (`fpp_01.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-5611_TIC-232624234.json](TOI-5611_TIC-232624234.json).
- Public light-curve file list: [TOI-5611_TIC-232624234_light-curve-files.csv](TOI-5611_TIC-232624234_light-curve-files.csv).
- Folded light and transit tables: [TOI-5611.01_transit_folded_light.csv](TOI-5611.01_transit_folded_light.csv) (the numbers of the picture), [TOI-5611.01_folded-light.csv](TOI-5611.01_folded-light.csv), [TOI-5611.01_transits.csv](TOI-5611.01_transits.csv), [TOI-5611.02_transit_folded_light.csv](TOI-5611.02_transit_folded_light.csv) (the numbers of the picture), [TOI-5611.02_folded-light.csv](TOI-5611.02_folded-light.csv), [TOI-5611.02_transits.csv](TOI-5611.02_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-5611, TIC 232624234, Gaia DR3 and DR4 1417451362162755328, 2MASS J17544658+5503512, WISE J175446.48+550351.2.
- Alternate spellings: TOI5611, TIC-232624234, TIC232624234.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
