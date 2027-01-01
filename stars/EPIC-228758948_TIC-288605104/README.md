# EPIC 228758948.01: a statistically validated planet, 3.8 Earth radii, 12.2015 days (TIC 288605104)

EPIC 228758948.01 is a statistically validated planet around EPIC 228758948 (TIC 288605104), 430 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 228758948.01 | 12.20153 | 3.83 | 0.83 % | 0.29 % | 0.23 % | validated |

![Folded light and single transits of EPIC 228758948.01, period 12.20153 days](EPIC-228758948.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 228758948.01 was first listed by Livingston et al. 2018.

A search of 52 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS and K2 light curves show 5 repeating dips of EPIC 228758948.01 every 12.20153 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.23 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Without the pixel-image check, EPIC 228758948.01 still has a false-positive probability of 0.25 percent and passes validation.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- EPIC 228758948.01, [Kalafatis (2026)](https://zenodo.org/records/23751525): their test gave a false-positive chance of 0.041 per cent.
- EPIC 228758948.01, [Livingston et al. (2018)](https://ui.adsabs.harvard.edu/abs/2018AJ....156...78L): they list it as a candidate with a 0.04 per cent false-positive chance.
- EPIC 228758948.01, [Kostov et al. (2019)](https://ui.adsabs.harvard.edu/abs/2019AJ....157..124K): their automated check calls the dip too weak.
- EPIC 228758948.01, [Livingston et al. (2018)](https://ui.adsabs.harvard.edu/abs/2018AJ....156...78L): a fainter star 9.0 arcseconds away is bright enough to cause the signal.
- EPIC 228758948.01, [Livingston et al. (2018)](https://ui.adsabs.harvard.edu/abs/2018AJ....156...78L): nearby stars left the true source unknown, so they did not validate it.
- EPIC 228758948.01, [frantorres14/exoplanets-classification-nasa-space-apps-challenge](https://github.com/frantorres14/exoplanets-classification-nasa-space-apps-challenge): their classifier gives a false-positive chance of 33.1 per cent.
- EPIC 228758948.01, [Livingston et al. (2018)](https://ui.adsabs.harvard.edu/abs/2018AJ....156...78L): a fainter neighbour 9.0 arcseconds away is bright enough to cause the signal.
- EPIC 228758948.01, [Kostov et al. (2019)](https://ui.adsabs.harvard.edu/abs/2019AJ....157..124K): its signal strength of 5.7 fell below their limit of 10, with no position check.
- EPIC 228758948.01, [ogienet/marion-survey](https://github.com/ogienet/marion-survey): an automated table listed twice the period at 24.40 days with unequal paired values.
- What I measure for EPIC 228758948.01: false-positive probability 0.23 percent, nearby false-positive probability 0.00057 percent, on-target probability 0.8223, signal-to-noise 39.3 sigma (`fpp_01.json`). All rules hold, also those for the source of the light, the strength of the signal and the period.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-228758948_TIC-288605104.json](EPIC-228758948_TIC-288605104.json).
- Public light-curve file list: [EPIC-228758948_TIC-288605104_light-curve-files.csv](EPIC-228758948_TIC-288605104_light-curve-files.csv).
- Folded light and transit tables: [EPIC-228758948.01_transit_folded_light.csv](EPIC-228758948.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-228758948.01_folded-light.csv](EPIC-228758948.01_folded-light.csv), [EPIC-228758948.01_transits.csv](EPIC-228758948.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 228758948, TIC 288605104, Gaia DR3 and DR4 3675107415294850816, 2MASS J12482386-0831393, WISE J124823.85-083139.2.
- Alternate spellings: EPIC-228758948, EPIC228758948, TIC-288605104, TIC288605104.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
