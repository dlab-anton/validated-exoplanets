# EPIC 201596733.01: a statistically validated planet, 2.8 Earth radii, 2.8964 days (TIC 363516247)

> Updated on 2026-12-31: checked candidate listings, known planets and dip descriptions.

> Updated on 2026-12-31: wrote down that the star is listed in a wide pair.

EPIC 201596733.01 is a statistically validated planet around EPIC 201596733 (TIC 363516247), 111 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 201596733.01 | 2.89635 | 2.79 | 1.9 % | 0.31 % | 0.19 % | validated |

![Folded light and single transits of EPIC 201596733.01, period 2.89635 days](EPIC-201596733.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 201596733.01 was first listed by Vanderburg et al. 2016 on 2015-11-24.

A search of 52 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS and K2 light curves show 18 repeating dips of EPIC 201596733.01 every 2.89635 days. One dip of EPIC 201596733.01, on barycentric Julian day 2459569.44, reads −5,054 ± 1,807 parts per million where the others give 3,071. Something else may overlap it, or the dip may be missing.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.19 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (1.9 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- EPIC 201596733.01, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in the TESS light, odd and even transits differ by 2.4 sigma.
- EPIC 201596733.01, [transit-trials](https://github.com/derek/transit-trials): another star 41 arcseconds away moves with this one.
- EPIC 201596733.01, [Barros et al. (2016)](https://ui.adsabs.harvard.edu/abs/2016A%26A...594A.100B): the transit may be grazing.
- EPIC 201596733.01, [Dressing et al. (2019)](https://ui.adsabs.harvard.edu/abs/2019AJ....158...87D): Gaia's second data release fits the star less well than a single star.
- What I measure for EPIC 201596733.01: false-positive probability 0.19 percent, nearby false-positive probability 0 percent, on-target probability 0.9999, signal-to-noise 19.5 sigma (`fpp_01.json`). All rules hold, also those for odd and even transits and the source of the light.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-201596733_TIC-363516247.json](EPIC-201596733_TIC-363516247.json).
- Public light-curve file list: [EPIC-201596733_TIC-363516247_light-curve-files.csv](EPIC-201596733_TIC-363516247_light-curve-files.csv).
- Folded light and transit tables: [EPIC-201596733.01_transit_folded_light.csv](EPIC-201596733.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-201596733.01_folded-light.csv](EPIC-201596733.01_folded-light.csv), [EPIC-201596733.01_transits.csv](EPIC-201596733.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 201596733, TIC 363516247, Gaia DR3 and DR4 3810767049715469056, 2MASS J11224298+0159359, WISE J112242.95+015935.6.
- Alternate spellings: EPIC-201596733, EPIC201596733, TIC-363516247, TIC363516247.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
