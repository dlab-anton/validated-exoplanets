# TOI-7739.01: a statistically validated planet, 2.1 Earth radii, 1.3451 days (TIC 47055436)

> Updated on 2026-12-30: added earlier doubt notes and measurements for TOI-7739.01.

> Updated on 2026-12-31: corrected who listed the signal first.

TOI-7739.01 is a statistically validated planet around TOI-7739 (TIC 47055436), 105 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-7739.01 | 1.34512 | 2.12 | 2.6 % | 0.62 % | 0.35 % | validated |

![Folded light and single transits of TOI-7739.01, period 1.34512 days](TOI-7739.01_transit.svg)

## Who found it

- In the lists I searched, TOI-7739.01 was first listed by Lafarga and co-authors in Zenodo record 19661443 on 2026-03-25.

A search of 48 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, ESO, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28.

## Why it passes as a planet

- Public TESS light curves show 66 repeating dips of TOI-7739.01 every 1.34512 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.35 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Without the pixel-image check, TOI-7739.01 still has a false-positive probability of 0.36 percent and passes validation.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.6 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-7739.01, [Machine-learned rankings of open TESS candidates](https://zenodo.org/records/25532749): the score for a planet is low or unsure.
- What I measure for TOI-7739.01: false-positive probability 0.35 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 15.7 sigma (`fpp_01.json`). All rules hold, also those for the odds.
- For TOI-7739.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io) noted: from the folded light alone, other causes came out above the limit. I measure false-positive probability 0.35 percent and nearby false-positive probability 0 percent, with pixel images and Gaia data added.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-7739_TIC-47055436.json](TOI-7739_TIC-47055436.json).
- Public light-curve file list: [TOI-7739_TIC-47055436_light-curve-files.csv](TOI-7739_TIC-47055436_light-curve-files.csv).
- Folded light and transit tables: [TOI-7739.01_transit_folded_light.csv](TOI-7739.01_transit_folded_light.csv) (the numbers of the picture), [TOI-7739.01_folded-light.csv](TOI-7739.01_folded-light.csv), [TOI-7739.01_transits.csv](TOI-7739.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-7739, TIC 47055436, Gaia DR3 and DR4 5739979360221204224, 2MASS J09363658-1120012, WISE J093636.52-112000.7.
- Alternate spellings: TOI7739, TIC-47055436, TIC47055436.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
