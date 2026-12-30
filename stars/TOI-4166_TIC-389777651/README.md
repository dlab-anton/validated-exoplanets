# TOI-4166.01: a statistically validated planet, 2.9 Earth radii, 5.2360 days (TIC 389777651)

I first published TOI-4166.01 on 2026-12-18 ([10.5281/zenodo.25397246](https://doi.org/10.5281/zenodo.25397246), December 2026). Here I measure it again with one program; it is not a new discovery. TOI-4166.01 is a statistically validated planet around TOI-4166 (TIC 389777651), 257 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-4166.01 | 5.23605 | 2.93 | 4.6 % | 1.1 % | 0.53 % | validated |

- TOI-4166.01: first published on 2026-12-18, [10.5281/zenodo.25397246](https://doi.org/10.5281/zenodo.25397246); measured again with the current program. Period 5.23605 days then, 5.23605 days now; radius 2.96 Earth radii then, 2.93 Earth radii now.

![Folded light and single transits of TOI-4166.01, period 5.23605 days](TOI-4166.01_transit.svg)

## Who found it

- TOI-4166.01 was first listed by TESS project on 2021-06-23.

Earlier work was searched on 2026-12-18, before the first publication on 2026-12-18 ([10.5281/zenodo.25397246](https://doi.org/10.5281/zenodo.25397246)).

## Why it passes as a planet

- Public TESS light curves show 43 repeating dips of TOI-4166.01 every 5.23605 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.53 percent. All 23 validation rules pass ([RULES.md](RULES.md)).

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (4.6 % and 2.1 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-4166.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-4166.01: false-positive probability 0.53 percent, nearby false-positive probability 0 percent, on-target probability 0.9995, signal-to-noise 14.1 sigma (`fpp_01.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/33e14eeeccda/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-4166_TIC-389777651.json](TOI-4166_TIC-389777651.json).
- Public light-curve file list: [TOI-4166_TIC-389777651_light-curve-files.csv](TOI-4166_TIC-389777651_light-curve-files.csv).
- Folded light and transit tables: [TOI-4166.01_folded-light.csv](TOI-4166.01_folded-light.csv), [TOI-4166.01_transits.csv](TOI-4166.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/33e14eeeccda/src/astronomy/again.py) (`python3 ../../programs/33e14eeeccda/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/33e14eeeccda/src/astronomy/twice.py --odds .` (or [twice](../../programs/33e14eeeccda/tools/twice)).
- Star identifiers: TOI-4166, TIC 389777651, Gaia DR3 and DR4 1147931783401470336, 2MASS J10245546+8445170, WISE J102455.17+844517.0.
- Alternate spellings: TOI4166, TIC-389777651, TIC389777651.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2026-12-30: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
