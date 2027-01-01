# TOI-1404.01: a statistically validated planet, 3.0 Earth radii, 6.8674 days (TIC 352239069)

> Updated on 2026-12-31: added Gaia's single velocity measurements of the star; checked candidate listings, known planets and dip descriptions.

I first published TOI-1404.01 on 2026-12-12 ([10.5281/zenodo.25144910](https://doi.org/10.5281/zenodo.25144910), December 2026). Here I measure it again with one program; it is not a new discovery. TOI-1404.01 is a statistically validated planet around TOI-1404 (TIC 352239069), 248 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-1404.01 | 6.86741 | 3.03 | 1.3 % | 0.46 % | 0.25 % | validated |

- TOI-1404.01: first published on 2026-12-12, [10.5281/zenodo.25144910](https://doi.org/10.5281/zenodo.25144910); measured again with the current program. Period 6.86741 days then, 6.86741 days now; radius 2.87 Earth radii then, 3.03 Earth radii now.

![Folded light and single transits of TOI-1404.01, period 6.86741 days](TOI-1404.01_transit.svg)

## Who found it

- In the lists I searched, TOI-1404.01 was first listed by TESS project on 2019-10-30.

Earlier work was searched on 2026-12-12, before the first publication on 2026-12-12 ([10.5281/zenodo.25144910](https://doi.org/10.5281/zenodo.25144910)).

## Why it passes as a planet

- Public TESS light curves show 100 repeating dips of TOI-1404.01 every 6.86741 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.25 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- The star may have a companion. With that case weighed in, the false-positive probability is 0.95 percent. This number is held against the limit of 1.5 percent.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- Gaia's summary says that the star's velocity varies (the test of Katz et al. 2023). None of its 36 single speeds makes that alone. Of 56 field stars of Gaia with lines of 16 km/s and a goodness near 4.0, about 29 per cent are pairs. So the star may have a companion, and the odds have to hold with a companion taken for certain (see "the star shows no sign of a companion" in [RULES.md](RULES.md)). For signal .01 the chance of another cause is then 0.027. With both cases, each weighted by its chance, it is 0.0095, and the limit is 0.015. This weighting is my own step.

## What others doubted, and what I found

- TOI-1404.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-1404.01: false-positive probability 0.25 percent, nearby false-positive probability 0 percent, on-target probability 0.9974, signal-to-noise 29.4 sigma (`fpp_01.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-1404_TIC-352239069.json](TOI-1404_TIC-352239069.json).
- Public light-curve file list: [TOI-1404_TIC-352239069_light-curve-files.csv](TOI-1404_TIC-352239069_light-curve-files.csv).
- Folded light and transit tables: [TOI-1404.01_transit_folded_light.csv](TOI-1404.01_transit_folded_light.csv) (the numbers of the picture), [TOI-1404.01_folded-light.csv](TOI-1404.01_folded-light.csv), [TOI-1404.01_transits.csv](TOI-1404.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-1404, TIC 352239069, Gaia DR3 and DR4 2238641309498813696, 2MASS J19284705+5836531, WISE J192847.05+583653.1.
- Alternate spellings: TOI1404, TIC-352239069, TIC352239069.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
