# TOI-4407.01: a statistically validated planet, 3.1 Earth radii, 7.1366 days (TIC 207238953)

> Updated on 2026-12-31: removed a remark that the scores of Lafarga et al. (2026) do not support.

TOI-4407.01 is a statistically validated planet around TOI-4407 (TIC 207238953), 198 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-4407.01 | 7.13664 | 3.08 | 1.53 % | 0.6 % | 0.33 % | validated |

![Folded light and single transits of TOI-4407.01, period 7.13664 days](TOI-4407.01_transit.svg)

## Who found it

- In the lists I searched, TOI-4407.01 was first listed by TESS project on 2021-08-27.

A search of 43 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 35 repeating dips of TOI-4407.01 every 7.13664 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.33 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (1.53 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-4407.01, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/): their note describes the candidate as a weak signal.
- TOI-4407.01, [Machine-learned rankings of open TESS candidates](https://zenodo.org/records/25532749): the score for a planet is low or unsure.
- TOI-4407.01, [Burt et al. (2025)](https://zenodo.org/records/15660705): their catalogue entry flags the signal as weak.
- TOI-4407.01, [transit-trials](https://github.com/derek/transit-trials): the dips hardly stand out from the other bumps in the light.
- TOI-4407.01, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/): their comment flags the signal as weak.
- TOI-4407.01, [Old Light](https://zenodo.org/records/25760120): the mirrored comment flags the signal as weak.
- TOI-4407.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- TOI-4407.01, [Lafarga et al. (2026)](https://zenodo.org/records/19661443): they give it a score of 0.9996 on a scale where 1 means a planet and 0 a false positive of the kind they did not simulate.
- TOI-4407.01, [Lafarga et al. (2026)](https://zenodo.org/records/19661443): the box search finds the signal only weakly.
- What I measure for TOI-4407.01: false-positive probability 0.33 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 15.8 sigma (`fpp_01.json`). All rules hold, also those for the strength of the signal and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-4407_TIC-207238953.json](TOI-4407_TIC-207238953.json).
- Public light-curve file list: [TOI-4407_TIC-207238953_light-curve-files.csv](TOI-4407_TIC-207238953_light-curve-files.csv).
- Folded light and transit tables: [TOI-4407.01_transit_folded_light.csv](TOI-4407.01_transit_folded_light.csv) (the numbers of the picture), [TOI-4407.01_folded-light.csv](TOI-4407.01_folded-light.csv), [TOI-4407.01_transits.csv](TOI-4407.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-4407, TIC 207238953, Gaia DR3 and DR4 4733464735160841344, 2MASS J03205265-5604183, WISE J032052.71-560418.2.
- Alternate spellings: TOI4407, TIC-207238953, TIC207238953.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
