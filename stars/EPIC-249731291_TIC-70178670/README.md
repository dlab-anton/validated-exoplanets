# EPIC 249731291: 2 statistically validated planets, .01 (10.2049 days), .02 (23.3259 days) (TIC 70178670)

> Updated on 2026-12-31: corrected which telescope recorded the dips.

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2027-01-01: corrected who first listed the signal.

EPIC 249731291 (TIC 70178670), 1049 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 249731291.01 | 10.20494 | 6.34 | 0.058 % | 0.0037 % | 0.053 % | validated |
| EPIC 249731291.02 | 23.32591 | 5.81 | 0.031 % | 0.057 % | 0.028 % | validated |

![Folded light and single transits of EPIC 249731291.01, period 10.20494 days](EPIC-249731291.01_transit.svg)

![Folded light and single transits of EPIC 249731291.02, period 23.32591 days](EPIC-249731291.02_transit.svg)

## Who found it

- In the lists I searched, EPIC 249731291.01 was first listed by zoo3hans on Zooniverse on 2018-05-21 (UTC, https://www.zooniverse.org/projects/ianc2/exoplanet-explorers/talk/785/527224?comment=1061231); newly validated here. Also listed by Dattilo et al. 2019, 2019-03-25 (UTC); Zink et al. 2021, 2021-09-06 (UTC); Berger et al. 2026.
- In the lists I searched, EPIC 249731291.02 was first listed by zoo3hans on Zooniverse on 2018-05-21 (UTC, https://www.zooniverse.org/projects/ianc2/exoplanet-explorers/talk/785/527224?comment=1061231); newly validated here. Also listed by ProtoJeb21 on Zooniverse, 2018-11-06 (UTC), https://www.zooniverse.org/projects/ianc2/exoplanet-explorers/talk/821/781738?comment=1294556; Zink et al. 2021, 2021-09-06 (UTC); Berger et al. 2026.

A search of 51 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why these pass as planets

- K2 recorded 8 usable dips for EPIC 249731291.01 (period 10.20494 days). TESS could not show their recurrence. K2 recorded three usable dips for EPIC 249731291.02 (period 23.32591 days). TESS could not show their recurrence.
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.053 percent and 0.028 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- EPIC 249731291.02, [frantorres14/exoplanets-classification-nasa-space-apps-challenge](https://github.com/frantorres14/exoplanets-classification-nasa-space-apps-challenge): their neural network puts the chance of a false alarm at 79.9 per cent.
- What I measure for EPIC 249731291.02: false-positive probability 0.028 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 13.9 sigma (`fpp_02.json`). All rules hold, also those for the odds.
- EPIC 249731291.01, [frantorres14/exoplanets-classification-nasa-space-apps-challenge](https://github.com/frantorres14/exoplanets-classification-nasa-space-apps-challenge): their neural network puts the chance of a false alarm at 81.3 per cent.
- What I measure for EPIC 249731291.01: false-positive probability 0.053 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 28.3 sigma (`fpp_01.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-249731291_TIC-70178670.json](EPIC-249731291_TIC-70178670.json).
- Public light-curve file list: [EPIC-249731291_TIC-70178670_light-curve-files.csv](EPIC-249731291_TIC-70178670_light-curve-files.csv).
- Folded light and transit tables: [EPIC-249731291.01_transit_folded_light.csv](EPIC-249731291.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-249731291.01_folded-light.csv](EPIC-249731291.01_folded-light.csv), [EPIC-249731291.01_transits.csv](EPIC-249731291.01_transits.csv), [EPIC-249731291.02_transit_folded_light.csv](EPIC-249731291.02_transit_folded_light.csv) (the numbers of the picture), [EPIC-249731291.02_folded-light.csv](EPIC-249731291.02_folded-light.csv), [EPIC-249731291.02_transits.csv](EPIC-249731291.02_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 249731291, TIC 70178670, Gaia DR3 and DR4 6257273914366076288, 2MASS J15100232-1848453, WISE J151002.32-184845.3.
- Alternate spellings: EPIC-249731291, EPIC249731291, TIC-70178670, TIC70178670.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: corrected who first listed the signal; said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
