# TOI-5504: 2 statistically validated planets, .01 (13.2435 days), .91 (32.4381 days) (TIC 95079513)

> Updated on 2026-12-30: corrected who first listed the signal.

> Updated on 2026-12-30: added earlier doubt notes and measurements for TOI-5504.01.

> Updated on 2026-12-30: says that one test, which is shown and does not decide, is not met.

> Updated on 2026-12-31: checked candidate listings, known planets and dip descriptions.

> Updated on 2027-01-01: corrected who first listed the signal.

TOI-5504 (TIC 95079513), 254 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-5504.01 | 13.24355 | 4.89 | 1.9 % | 0.72 % | 0.49 % | validated |
| TOI-5504.91 | 32.43812 | 3.44 | 1 % | 0.38 % | 0.18 % | validated |

![Folded light and single transits of TOI-5504.01, period 13.24355 days](TOI-5504.01_transit.svg)

![Folded light and single transits of TOI-5504.91, period 32.43812 days](TOI-5504.91_transit.svg)

## Who found it

- In the lists I searched, TOI-5504.01 was first listed by TESS project on 2022-04-20.
- In the lists I searched, TOI-5504.91 was first listed by the Bayesian Exoplanets catalogue on 2026-05-20, and by Brown on 2026-10-12 in Zenodo record 23297362, as too weak.

A search of 51 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, DataCite, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why these pass as planets

- Public TESS light curves show 10 dips of TOI-5504.01 (13.24355 days) and 5 dips of TOI-5504.91 (32.43812 days). One dip of TOI-5504.01, on barycentric Julian day 2461059.57, reads 719 ± 191 parts per million where the others give 1,823. Something else may overlap it, or the dip may be missing.
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.49 percent and 0.18 percent. Full rule results are in [RULES.md](RULES.md).

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .01: with public TRICERATOPS alone it would not pass (1.9 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-5504.01, [Machine-learned rankings of open TESS candidates](https://zenodo.org/records/25532749): the score for a planet is low or unsure.
- What I measure for TOI-5504.01: false-positive probability 0.49 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 27.0 sigma (`fpp_01.json`). All rules that decide hold, also those for the odds. One more test is shown and does not decide: one part of the light shows no clear dip where dips should be; the numbers are in `RULES.md`.
- TOI-5504.91, [Brown (2026)](https://zenodo.org/records/23297362): the signal stays below the limit of their search, and some dips fall where the telescope was disturbed.
- What I measure for TOI-5504.91: false-positive probability 0.18 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 10.5 sigma (`fpp_91.json`). All rules hold, also those for the strength of the signal.
- For TOI-5504.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io) noted: from the folded light alone, other causes came out above the limit. I measure false-positive probability 0.49 percent and nearby false-positive probability 0 percent, with pixel images and Gaia data added.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-5504_TIC-95079513.json](TOI-5504_TIC-95079513.json).
- Public light-curve file list: [TOI-5504_TIC-95079513_light-curve-files.csv](TOI-5504_TIC-95079513_light-curve-files.csv).
- Folded light and transit tables: [TOI-5504.01_transit_folded_light.csv](TOI-5504.01_transit_folded_light.csv) (the numbers of the picture), [TOI-5504.01_folded-light.csv](TOI-5504.01_folded-light.csv), [TOI-5504.01_transits.csv](TOI-5504.01_transits.csv), [TOI-5504.91_transit_folded_light.csv](TOI-5504.91_transit_folded_light.csv) (the numbers of the picture), [TOI-5504.91_folded-light.csv](TOI-5504.91_folded-light.csv), [TOI-5504.91_transits.csv](TOI-5504.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-5504, TIC 95079513, Gaia DR3 and DR4 872158672130162176, 2MASS J07382911+2654346, WISE J073829.11+265434.3.
- Alternate spellings: TOI5504, TIC-95079513, TIC95079513.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 7, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
