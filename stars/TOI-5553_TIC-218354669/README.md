# TOI-5553.01: a statistically validated planet, 1.5 Earth radii, 1.7619 days (TIC 218354669)

TOI-5553.01 is a statistically validated planet around TOI-5553 (TIC 218354669), 103 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-5553.01 | 1.76187 | 1.48 | 3 % | 0.73 % | 0.43 % | validated |

![Folded light and single transits of TOI-5553.01, period 1.76187 days](TOI-5553.01_transit.svg)

## Who found it

- In the lists I searched, TOI-5553.01 was first listed by TESS project on 2022-05-17.

A search of 51 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, DACE and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 51 repeating dips of TOI-5553.01 every 1.76187 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.43 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (3 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-5553.01, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/): the signal is weak, and the star may vary.
- TOI-5553.01, [Lafarga et al. (2026)](https://zenodo.org/records/19661443): the box search finds the signal only weakly.
- TOI-5553.01, [Machine-learned rankings of open TESS candidates](https://zenodo.org/records/25532749), [ExoMiner++ 2.0](https://zenodo.org/records/18355195): the score for a planet is low or unsure.
- TOI-5553.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-5553.01: false-positive probability 0.43 percent, nearby false-positive probability 0 percent, on-target probability 0.9998, signal-to-noise 10.0 sigma (`fpp_01.json`). All rules hold, also those for the source of the light, the strength of the signal and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-5553_TIC-218354669.json](TOI-5553_TIC-218354669.json).
- Public light-curve file list: [TOI-5553_TIC-218354669_light-curve-files.csv](TOI-5553_TIC-218354669_light-curve-files.csv).
- Folded light and transit tables: [TOI-5553.01_transit_folded_light.csv](TOI-5553.01_transit_folded_light.csv) (the numbers of the picture), [TOI-5553.01_folded-light.csv](TOI-5553.01_folded-light.csv), [TOI-5553.01_transits.csv](TOI-5553.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-5553, TIC 218354669, Gaia DR3 and DR4 32602894881203456, 2MASS J02520044+1503225, WISE J025200.49+150320.9.
- Alternate spellings: TOI5553, TIC-218354669, TIC218354669.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
