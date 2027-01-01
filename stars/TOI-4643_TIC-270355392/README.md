# TOI-4643.01: a statistically validated planet, 1.3 Earth radii, 5.0257 days (TIC 270355392)

> Updated on 2027-01-01: explained the difference from published odds.

I first published TOI-4643.01 on 2026-12-12 ([10.5281/zenodo.25127760](https://doi.org/10.5281/zenodo.25127760), December 2026). Here I measure it again with one program; it is not a new discovery. TOI-4643.01 is a statistically validated planet around TOI-4643 (TIC 270355392), 40 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-4643.01 | 5.02565 | 1.31 | 4.5 % | 0.61 % | 0.53 % | validated |

- TOI-4643.01: first published on 2026-12-12, [10.5281/zenodo.25127760](https://doi.org/10.5281/zenodo.25127760); measured again with the current program. Period 5.02566 days then, 5.02565 days now; radius 1.33 Earth radii then, 1.31 Earth radii now.

![Folded light and single transits of TOI-4643.01, period 5.02565 days](TOI-4643.01_transit.svg)

## Who found it

- In the lists I searched, TOI-4643.01 was first listed by TESS project on 2021-11-19.

Earlier work was searched on 2026-12-08, before the first publication on 2026-12-12 ([10.5281/zenodo.25127760](https://doi.org/10.5281/zenodo.25127760)).

## Why it passes as a planet

- Public TESS light curves show 24 repeating dips of TOI-4643.01 every 5.02565 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.53 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (4.5 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-4643.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-4643.01: false-positive probability 0.53 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 11.8 sigma (`fpp_01.json`). All rules hold, also those for the odds.

## Later comparison with published odds

- Kunimoto et al. (2025, TESS) gave TOI-4643.01 a false-positive probability of 0.0399 (limit 0.015) from the same 24 transits. My public model alone also exceeds 0.015 (0.0453); Gaia companion limits bring it to 0.00532.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-4643_TIC-270355392.json](TOI-4643_TIC-270355392.json).
- Public light-curve file list: [TOI-4643_TIC-270355392_light-curve-files.csv](TOI-4643_TIC-270355392_light-curve-files.csv).
- Folded light and transit tables: [TOI-4643.01_transit_folded_light.csv](TOI-4643.01_transit_folded_light.csv) (the numbers of the picture), [TOI-4643.01_folded-light.csv](TOI-4643.01_folded-light.csv), [TOI-4643.01_transits.csv](TOI-4643.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-4643, TIC 270355392, Gaia DR3 and DR4 2518186196623435776, 2MASS J02085233+0418231, WISE J020852.31+041824.3.
- Alternate spellings: TOI4643, TIC-270355392, TIC270355392.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
