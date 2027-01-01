# EPIC 220616148: 2 statistically validated planets, .01 (6.7351 days), .02 (15.1487 days) (TIC 401493706)

> Updated on 2026-12-31: corrected which telescope recorded the dips.

> Updated on 2026-12-31: corrected who listed the signal first.

EPIC 220616148 (TIC 401493706), 699 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 220616148.01 | 6.73515 | 2.78 | 1.3 % | 0.8 % | 0.54 % | validated |
| EPIC 220616148.02 | 15.14874 | 2.75 | 1.46 % | 0.84 % | 0.59 % | validated |

![Folded light and single transits of EPIC 220616148.01, period 6.73515 days](EPIC-220616148.01_transit.svg)

![Folded light and single transits of EPIC 220616148.02, period 15.14874 days](EPIC-220616148.02_transit.svg)

## Who found it

- In the lists I searched, EPIC 220616148.01 was first listed by Dattilo et al. 2019.
- In the lists I searched, EPIC 220616148.02 was first listed by Kruse et al. 2019.

A search of 51 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why these pass as planets

- K2 recorded 9 usable dips for EPIC 220616148.01 (period 6.73515 days). TESS could not show their recurrence. K2 recorded three usable dips for EPIC 220616148.02 (period 15.14874 days). TESS could not show their recurrence.
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.54 percent and 0.59 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- EPIC 220616148.01, [frantorres14/exoplanets-classification-nasa-space-apps-challenge](https://github.com/frantorres14/exoplanets-classification-nasa-space-apps-challenge): their neural network puts the chance of a false alarm at 61 per cent.
- What I measure for EPIC 220616148.01: false-positive probability 0.54 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 17.4 sigma (`fpp_01.json`). All rules hold, also those for the odds.
- EPIC 220616148.02, [frantorres14/exoplanets-classification-nasa-space-apps-challenge](https://github.com/frantorres14/exoplanets-classification-nasa-space-apps-challenge): their neural network puts the chance of a false alarm at 59.5 per cent.
- What I measure for EPIC 220616148.02: false-positive probability 0.59 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 10.4 sigma (`fpp_02.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-220616148_TIC-401493706.json](EPIC-220616148_TIC-401493706.json).
- Public light-curve file list: [EPIC-220616148_TIC-401493706_light-curve-files.csv](EPIC-220616148_TIC-401493706_light-curve-files.csv).
- Folded light and transit tables: [EPIC-220616148.01_transit_folded_light.csv](EPIC-220616148.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-220616148.01_folded-light.csv](EPIC-220616148.01_folded-light.csv), [EPIC-220616148.01_transits.csv](EPIC-220616148.01_transits.csv), [EPIC-220616148.02_transit_folded_light.csv](EPIC-220616148.02_transit_folded_light.csv) (the numbers of the picture), [EPIC-220616148.02_folded-light.csv](EPIC-220616148.02_folded-light.csv), [EPIC-220616148.02_transits.csv](EPIC-220616148.02_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 220616148, TIC 401493706, Gaia DR3 and DR4 2581107433150151936, 2MASS J00570055+0923097, WISE J005700.55+092309.6.
- Alternate spellings: EPIC-220616148, EPIC220616148, TIC-401493706, TIC401493706.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
