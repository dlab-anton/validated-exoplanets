# TOI-4093: 2 statistically validated planets, .01 (10.4722 days), .02 (17.7033 days) (TIC 284454822)

I first published these 2 planets around TOI-4093 (TIC 284454822), 260 parsecs away one by one in December 2026 (DOIs below). Here I measure them again with one program; nothing here is a new discovery. TOI-4093 (TIC 284454822), 260 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-4093.01 | 10.47220 | 3.48 | 2.9 % | 0.31 % | 0.16 % | validated |
| TOI-4093.02 | 17.70333 | 3.40 | 4.3 % | 0.56 % | 0.23 % | validated |

- TOI-4093.01: first published on 2026-12-12, [10.5281/zenodo.25130095](https://doi.org/10.5281/zenodo.25130095); measured again with the current program. Period 10.47222 days then, 10.47220 days now; radius 3.35 Earth radii then, 3.48 Earth radii now.
- TOI-4093.02: first published on 2026-12-12, [10.5281/zenodo.25130095](https://doi.org/10.5281/zenodo.25130095); measured again with the current program. Period 17.70335 days then, 17.70333 days now; radius 3.15 Earth radii then, 3.40 Earth radii now.

![Folded light and single transits of TOI-4093.01, period 10.47220 days](TOI-4093.01_transit.svg)

![Folded light and single transits of TOI-4093.02, period 17.70333 days](TOI-4093.02_transit.svg)

## Who found it

- In the lists I searched, TOI-4093.01 was first listed by TESS project on 2021-06-23.
- In the lists I searched, TOI-4093.02 was first listed by TESS project on 2023-03-02.

Earlier work was searched on 2026-12-12, before the first publication on 2026-12-12 ([10.5281/zenodo.25130095](https://doi.org/10.5281/zenodo.25130095)).

## Why these pass as planets

- Public TESS light curves show 84 dips of TOI-4093.01 (10.47220 days) and 42 dips of TOI-4093.02 (17.70333 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.16 percent and 0.23 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .01: with public TRICERATOPS alone it would not pass (2.9 % and 2.1 % for a neighbouring star); pixel images that exclude neighbouring stars bring it down.
- For .02: with public TRICERATOPS alone it would not pass (4.3 % and 2.9 % for a neighbouring star); pixel images that exclude neighbouring stars bring it down.

## What others doubted, and what I found

- TOI-4093.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-4093.01: false-positive probability 0.16 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 30.4 sigma (`fpp_01.json`). All rules hold, also those for the odds.
- TOI-4093.02, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-4093.02: false-positive probability 0.23 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 21.4 sigma (`fpp_02.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-4093_TIC-284454822.json](TOI-4093_TIC-284454822.json).
- Public light-curve file list: [TOI-4093_TIC-284454822_light-curve-files.csv](TOI-4093_TIC-284454822_light-curve-files.csv).
- Folded light and transit tables: [TOI-4093.01_transit_folded_light.csv](TOI-4093.01_transit_folded_light.csv) (the numbers of the picture), [TOI-4093.01_folded-light.csv](TOI-4093.01_folded-light.csv), [TOI-4093.01_transits.csv](TOI-4093.01_transits.csv), [TOI-4093.02_transit_folded_light.csv](TOI-4093.02_transit_folded_light.csv) (the numbers of the picture), [TOI-4093.02_folded-light.csv](TOI-4093.02_folded-light.csv), [TOI-4093.02_transits.csv](TOI-4093.02_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-4093, TIC 284454822, Gaia DR3 and DR4 2239441032408799360, 2MASS J19225730+5925531, WISE J192257.25+592552.5.
- Alternate spellings: TOI4093, TIC-284454822, TIC284454822.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
