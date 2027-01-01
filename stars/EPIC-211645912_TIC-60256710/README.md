# EPIC 211645912.01: a statistically validated planet, 1.8 Earth radii, 10.6762 days (TIC 60256710)

> Updated on 2026-12-31: corrected which telescope recorded the dips.

EPIC 211645912.01 is a statistically validated planet around EPIC 211645912 (TIC 60256710), 343 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 211645912.01 | 10.67618 | 1.79 | 6.1 % | 2.3 % | 1.3 % | validated |

![Folded light and single transits of EPIC 211645912.01, period 10.67618 days](EPIC-211645912.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 211645912.01 was first listed by Pope et al. 2016.

A search of 52 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- K2 recorded 8 usable dips for EPIC 211645912.01 (period 10.67618 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1.3 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (6.1 %); Gaia's limits on unseen companions bring it down.
- EPIC 211645912.01 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- EPIC 211645912.01, [Kostov et al. (2019)](https://ui.adsabs.harvard.edu/abs/2019AJ....157..124K): their automated check calls the dip too weak.
- EPIC 211645912.01, [de Leon et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021MNRAS.508..195D): the star turns in about 10.8 days, close to the period of the transits.
- What I measure for EPIC 211645912.01: false-positive probability 1.3 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 15.9 sigma (`fpp_01.json`). All rules hold, also those for the source of the light, the strength of the signal and the period.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-211645912_TIC-60256710.json](EPIC-211645912_TIC-60256710.json).
- Public light-curve file list: [EPIC-211645912_TIC-60256710_light-curve-files.csv](EPIC-211645912_TIC-60256710_light-curve-files.csv).
- Folded light and transit tables: [EPIC-211645912.01_transit_folded_light.csv](EPIC-211645912.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-211645912.01_folded-light.csv](EPIC-211645912.01_folded-light.csv), [EPIC-211645912.01_transits.csv](EPIC-211645912.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 211645912, TIC 60256710, Gaia DR3 and DR4 652404952445529088, 2MASS J08195930+1510404, WISE J081959.29+151040.3.
- Alternate spellings: EPIC-211645912, EPIC211645912, TIC-60256710, TIC60256710.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
