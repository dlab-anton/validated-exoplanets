# TOI-5069.01: a statistically validated planet, 3.5 Earth radii, 8.8611 days (TIC 381360757)

I first published TOI-5069.01 on 2026-12-18 ([10.5281/zenodo.25385989](https://doi.org/10.5281/zenodo.25385989), December 2026). Here I measure it again with one program; it is not a new discovery. TOI-5069.01 is a statistically validated planet around TOI-5069 (TIC 381360757), 228 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-5069.01 | 8.86111 | 3.51 | 0.24 % | 0.14 % | 0.099 % | validated |

- TOI-5069.01: first published on 2026-12-18, [10.5281/zenodo.25385989](https://doi.org/10.5281/zenodo.25385989); measured again with the current program. Period 8.86108 days then, 8.86111 days now; radius 3.41 Earth radii then, 3.51 Earth radii now.

![Folded light and single transits of TOI-5069.01, period 8.86111 days](TOI-5069.01_transit.svg)

## Who found it

- In the lists I searched, TOI-5069.01 was first listed by TESS project on 2022-01-06.

Earlier work was searched on 2026-12-18, before the first publication on 2026-12-18 ([10.5281/zenodo.25385989](https://doi.org/10.5281/zenodo.25385989)).

## Why it passes as a planet

- Public TESS light curves show 12 repeating dips of TOI-5069.01 every 8.86111 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.099 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- El-Badry et al. (2021) list a possible companion 26.27 arcseconds away. Gaia sees two separate stars. This pair alone cannot tell me whether another star is hidden.

## What others doubted, and what I found

- TOI-5069.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-5069.01: false-positive probability 0.099 percent, nearby false-positive probability 0.00016 percent, on-target probability 0.9982, signal-to-noise 11.0 sigma (`fpp_01.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-5069_TIC-381360757.json](TOI-5069_TIC-381360757.json).
- Public light-curve file list: [TOI-5069_TIC-381360757_light-curve-files.csv](TOI-5069_TIC-381360757_light-curve-files.csv).
- Folded light and transit tables: [TOI-5069.01_transit_folded_light.csv](TOI-5069.01_transit_folded_light.csv) (the numbers of the picture), [TOI-5069.01_folded-light.csv](TOI-5069.01_folded-light.csv), [TOI-5069.01_transits.csv](TOI-5069.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-5069, HD 19401, TIC 381360757, Gaia DR3 and DR4 31262585911461120, 2MASS J03074099+1519294.
- Alternate spellings: TOI5069, HD-19401, HD19401, TIC-381360757, TIC381360757.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
