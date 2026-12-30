# TOI-5731.01: a statistically validated planet, 3.5 Earth radii, 90.1021 days (TIC 188668950)

I first published TOI-5731.01 on 2026-12-13 ([10.5281/zenodo.25164286](https://doi.org/10.5281/zenodo.25164286), December 2026). Here I measure it again with one program; it is not a new discovery. TOI-5731.01 is a statistically validated planet around TOI-5731 (TIC 188668950), 109 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-5731.01 | 90.10208 | 3.53 | 0.91 % | 0.21 % | 0.15 % | validated |

- TOI-5731.01: first published on 2026-12-13, [10.5281/zenodo.25164286](https://doi.org/10.5281/zenodo.25164286); measured again with the current program. Period 90.10233 days then, 90.10208 days now; radius 3.74 Earth radii then, 3.53 Earth radii now.

![Folded light and single transits of TOI-5731.01, period 90.10208 days](TOI-5731.01_transit.svg)

## Who found it

- TOI-5731.01 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user eisner on 2022-01-18.

Earlier work was searched on 2026-12-13, before the first publication on 2026-12-13 ([10.5281/zenodo.25164286](https://doi.org/10.5281/zenodo.25164286)).

## Why it passes as a planet

- Public TESS light curves show 5 repeating dips of TOI-5731.01 every 90.10208 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.15 percent. All 22 validation rules pass ([RULES.md](RULES.md)).

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- TOI-5731.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-5731.01: false-positive probability 0.15 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 19.0 sigma (`fpp_01.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/33e14eeeccda/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-5731_TIC-188668950.json](TOI-5731_TIC-188668950.json).
- Public light-curve file list: [TOI-5731_TIC-188668950_light-curve-files.csv](TOI-5731_TIC-188668950_light-curve-files.csv).
- Folded light and transit tables: [TOI-5731.01_folded-light.csv](TOI-5731.01_folded-light.csv), [TOI-5731.01_transits.csv](TOI-5731.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/33e14eeeccda/src/astronomy/again.py) (`python3 ../../programs/33e14eeeccda/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/33e14eeeccda/src/astronomy/twice.py --odds .` (or [twice](../../programs/33e14eeeccda/tools/twice)).
- Star identifiers: TOI-5731, TIC 188668950, Gaia DR3 and DR4 1416113256511239040, 2MASS J17202383+5225597, WISE J172023.74+522600.2.
- Alternate spellings: TOI5731, TIC-188668950, TIC188668950.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2026-12-30: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
