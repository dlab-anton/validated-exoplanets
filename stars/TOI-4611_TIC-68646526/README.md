# TOI-4611.01: a statistically validated planet, 2.3 Earth radii, 5.2290 days (TIC 68646526)

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2027-01-01: corrected who first listed the signal.

I first published TOI-4611.01 on 2026-12-19 ([10.5281/zenodo.25405574](https://doi.org/10.5281/zenodo.25405574), December 2026). Here I measure it again with one program; it is not a new discovery. TOI-4611.01 is a statistically validated planet around TOI-4611 (EPIC 247164043, TIC 68646526), 128 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-4611.01 | 5.22900 | 2.29 | 1.8 % | 0.41 % | 0.21 % | validated |

- TOI-4611.01: first published on 2026-12-19, [10.5281/zenodo.25405574](https://doi.org/10.5281/zenodo.25405574); measured again with the current program. Period 5.22901 days then, 5.22900 days now; radius 2.29 Earth radii then, 2.29 Earth radii now.

![Folded light and single transits of TOI-4611.01, period 5.22900 days](TOI-4611.01_transit.svg)

## Who found it

- In the lists I searched, TOI-4611.01 was first listed by zoo3hans on Zooniverse on 2018-05-21 (UTC, https://www.zooniverse.org/projects/ianc2/exoplanet-explorers/talk/785/528177?comment=903003); validated here again. Also listed by Dattilo et al. 2019, 2019-03-25 (UTC); Zink et al. 2021, 2021-09-06 (UTC); TESS project, 2021-11-09 (UTC); 2 more in the star's record. The TESS mission's own signal search detected the signal too.

Earlier work was searched on 2026-12-19, before the first publication on 2026-12-19 ([10.5281/zenodo.25405574](https://doi.org/10.5281/zenodo.25405574)).

## Why it passes as a planet

- Public TESS and K2 light curves show 14 repeating dips of TOI-4611.01 every 5.22900 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.21 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (1.8 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-4611.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-4611.01: false-positive probability 0.21 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 41.6 sigma (`fpp_01.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-4611_TIC-68646526.json](TOI-4611_TIC-68646526.json).
- Public light-curve file list: [TOI-4611_TIC-68646526_light-curve-files.csv](TOI-4611_TIC-68646526_light-curve-files.csv).
- Folded light and transit tables: [TOI-4611.01_transit_folded_light.csv](TOI-4611.01_transit_folded_light.csv) (the numbers of the picture), [TOI-4611.01_folded-light.csv](TOI-4611.01_folded-light.csv), [TOI-4611.01_transits.csv](TOI-4611.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-4611, EPIC 247164043, HD 284927, TIC 68646526, Gaia DR3 and DR4 3408408740991353344.
- Alternate spellings: TOI4611, EPIC-247164043, EPIC247164043, HD-284927, HD284927, TIC-68646526.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: corrected who first listed the signal; said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
