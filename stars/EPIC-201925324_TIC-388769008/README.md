# EPIC 201925324.01: a statistically validated planet, 2.5 Earth radii, 15.4751 days (TIC 388769008)

> Updated on 2026-12-31: corrected which telescope recorded the dips.

> Updated on 2027-01-01: corrected who first listed the signal.

EPIC 201925324.01 is a statistically validated planet around EPIC 201925324 (TIC 388769008), 350 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 201925324.01 | 15.47514 | 2.50 | 1.3 % | 0.59 % | 0.42 % | validated |

![Folded light and single transits of EPIC 201925324.01, period 15.47514 days](EPIC-201925324.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 201925324.01 was first listed by Vidar87 on Zooniverse on 2017-08-28 (UTC, https://www.zooniverse.org/projects/ianc2/exoplanet-explorers/talk/821/320198?comment=712396); newly validated here. Also listed by Kruse et al. 2019, 2019-07-25 (UTC); Zink et al. 2021, 2021-09-06 (UTC); Berger et al. 2026.

A search of 51 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, DACE and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- K2 recorded 4 usable dips for EPIC 201925324.01 (period 15.47514 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.42 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- EPIC 201925324.01, [Armstrong et al. (2015)](https://ui.adsabs.harvard.edu/abs/2015A%26A...579A..19A): the star itself varies by 1.6 per cent in 15.75 days, close to the period of the transits.
- EPIC 201925324.01, [The International Variable Star Index](https://www.aavso.org/vsx/): the star varies in 15.75 days.
- What I measure for EPIC 201925324.01: false-positive probability 0.42 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 11.0 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the period.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-201925324_TIC-388769008.json](EPIC-201925324_TIC-388769008.json).
- Public light-curve file list: [EPIC-201925324_TIC-388769008_light-curve-files.csv](EPIC-201925324_TIC-388769008_light-curve-files.csv).
- Folded light and transit tables: [EPIC-201925324.01_transit_folded_light.csv](EPIC-201925324.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-201925324.01_folded-light.csv](EPIC-201925324.01_folded-light.csv), [EPIC-201925324.01_transits.csv](EPIC-201925324.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 201925324, TIC 388769008, Gaia DR3 and DR4 3913715526014920192, 2MASS J11253593+0752187, WISE J112535.90+075218.8.
- Alternate spellings: EPIC-201925324, EPIC201925324, TIC-388769008, TIC388769008.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: corrected who first listed the signal; said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
