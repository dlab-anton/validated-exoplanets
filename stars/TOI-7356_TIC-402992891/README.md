# TOI-7356: 2 statistically validated planets, .01 (17.3984 days), .91 (8.0058 days) (TIC 402992891)

> Updated on 2026-12-31: says in the noise rule that the signal came from my own search.

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2027-01-01: corrected who first listed the signal.

I first published these 2 planets around TOI-7356 (TIC 402992891), 166 parsecs away one by one in December 2026 (DOIs below). Here I measure them again with one program; nothing here is a new discovery. TOI-7356 (TIC 402992891), 166 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-7356.01 | 17.39839 | 3.80 | 1.53 % | 0.51 % | 0.25 % | validated |
| TOI-7356.91 | 8.00583 | 2.64 | 2.7 % | 0.88 % | 0.45 % | validated |

- TOI-7356.01: first published on 2026-12-16, [10.5281/zenodo.25304883](https://doi.org/10.5281/zenodo.25304883); measured again with the current program. Period 17.39840 days then, 17.39839 days now; radius 3.82 Earth radii then, 3.80 Earth radii now.
- TOI-7356.91: first published on 2026-12-21, [10.5281/zenodo.25490617](https://doi.org/10.5281/zenodo.25490617); measured again with the current program. Period 8.00584 days then, 8.00583 days now; radius 2.59 Earth radii then, 2.64 Earth radii now.

![Folded light and single transits of TOI-7356.01, period 17.39839 days](TOI-7356.01_transit.svg)

![Folded light and single transits of TOI-7356.91, period 8.00583 days](TOI-7356.91_transit.svg)

## Who found it

- TOI-7356.01 was reported earlier by mase22 on Zooniverse (2022) and the Exoplanet Follow-up Observing Program (ExoFOP) user eisner (community candidate) (by 2022-11-22, exact date unknown). The order of the reports is unknown.
- In the lists I searched, TOI-7356.91 was first listed by the Bayesian Exoplanets catalogue on 2026-09-24, and again by eumemic/exoplanets on GitHub on 2026-10-08.

Earlier work was searched on 2026-12-16 before 2026-12-16 ([10.5281/zenodo.25304883](https://doi.org/10.5281/zenodo.25304883)) and 2026-12-20 before 2026-12-21 ([10.5281/zenodo.25490617](https://doi.org/10.5281/zenodo.25490617)).

## Why these pass as planets

- Public TESS light curves show 3 dips of TOI-7356.01 (17.39839 days) and 7 dips of TOI-7356.91 (8.00583 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.25 percent and 0.45 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- For .01: with public TRICERATOPS alone it would not pass (1.53 %); Gaia's limits on unseen companions bring it down.
- For .91: with public TRICERATOPS alone it would not pass (2.7 %); Gaia's limits on unseen companions bring it down.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-7356_TIC-402992891.json](TOI-7356_TIC-402992891.json).
- Public light-curve file list: [TOI-7356_TIC-402992891_light-curve-files.csv](TOI-7356_TIC-402992891_light-curve-files.csv).
- Folded light and transit tables: [TOI-7356.01_transit_folded_light.csv](TOI-7356.01_transit_folded_light.csv) (the numbers of the picture), [TOI-7356.01_folded-light.csv](TOI-7356.01_folded-light.csv), [TOI-7356.01_transits.csv](TOI-7356.01_transits.csv), [TOI-7356.91_transit_folded_light.csv](TOI-7356.91_transit_folded_light.csv) (the numbers of the picture), [TOI-7356.91_folded-light.csv](TOI-7356.91_folded-light.csv), [TOI-7356.91_transits.csv](TOI-7356.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-7356, TIC 402992891, Gaia DR3 and DR4 2760577967373990784, 2MASS J23493820+1105307, WISE J234938.26+110530.5.
- Alternate spellings: TOI7356, TIC-402992891, TIC402992891.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: corrected who first listed the signal; said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
