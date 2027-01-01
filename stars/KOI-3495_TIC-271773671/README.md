# KOI-3495.01: a statistically validated planet, 1.6 Earth radii, 17.6064 days (TIC 271773671)

KOI-3495.01 is a statistically validated planet around KOI-3495 (KIC 9474756, TIC 271773671), 1396 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), Kepler and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| KOI-3495.01 | 17.60637 | 1.58 | 1.45 % | 0.94 % | 0.87 % | validated |

![Folded light and single transits of KOI-3495.01, period 17.60637 days](KOI-3495.01_transit.svg)

## Who found it

- In the lists I searched, KOI-3495.01 was first listed by Kepler project.

A search of 52 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Kepler recorded 67 usable dips for KOI-3495.01 (period 17.60637 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in Kepler light, 2 of 1343 recovered periods were wrong.
- Telescope pixel images rule out 54 of 66 nearby stars as the source of the dip. The false-positive probability counts the others.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.87 percent. All 25 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- KOI-3495.01, [A synthetic classifier of Kepler candidates](https://zenodo.org/records/20557165): the score for a planet is low or unsure.
- KOI-3495.01, [Morton et al. (2016)](https://ui.adsabs.harvard.edu/abs/2016ApJ...822...86M): their false-positive chance is 0.6 per cent, listed only as a candidate.
- KOI-3495.01, [A calibrated regression on Kepler candidates](https://zenodo.org/records/25624622): the score for a planet lies in its uncertain range.
- KOI-3495.01, [Valizadegan et al. (2023)](https://ui.adsabs.harvard.edu/abs/2023AJ....166...28V): their classifier's planet score was 0.541, or 0.791 counting other candidates, leaving it unvalidated.
- KOI-3495.01, [Ziegler et al. (2017)](https://ui.adsabs.harvard.edu/abs/2017AJ....153...66Z): their list calls this a cool red star, conflicting with Sun-like temperatures elsewhere.
- What I measure for KOI-3495.01: false-positive probability 0.87 percent, nearby false-positive probability 0 percent, on-target probability 0.9653, signal-to-noise 8.3 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [KOI-3495_TIC-271773671.json](KOI-3495_TIC-271773671.json).
- Public light-curve file list: [KOI-3495_TIC-271773671_light-curve-files.csv](KOI-3495_TIC-271773671_light-curve-files.csv).
- Folded light and transit tables: [KOI-3495.01_transit_folded_light.csv](KOI-3495.01_transit_folded_light.csv) (the numbers of the picture), [KOI-3495.01_folded-light.csv](KOI-3495.01_folded-light.csv), [KOI-3495.01_transits.csv](KOI-3495.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: KOI-3495, KIC 9474756, TIC 271773671, Gaia DR3 and DR4 2080024971807131392, 2MASS J19421289+4601448.
- Alternate spellings: KOI3495, KIC-9474756, KIC9474756, TIC-271773671, TIC271773671.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, Kepler and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
