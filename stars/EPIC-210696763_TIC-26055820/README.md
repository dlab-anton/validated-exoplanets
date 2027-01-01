# EPIC 210696763: 2 statistically validated planets, .01 (3.6498 days), .02 (5.7674 days) (TIC 26055820)

> Updated on 2026-12-31: corrected which telescope recorded the dips.

> Updated on 2027-01-01: corrected who first listed the signal.

EPIC 210696763 (TIC 26055820), 93 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 210696763.01 | 3.64979 | 1.26 | 4.3 % | 0.99 % | 0.78 % | validated |
| EPIC 210696763.02 | 5.76745 | 1.46 | 4.3 % | 0.95 % | 0.72 % | validated |

![Folded light and single transits of EPIC 210696763.01, period 3.64979 days](EPIC-210696763.01_transit.svg)

![Folded light and single transits of EPIC 210696763.02, period 5.76745 days](EPIC-210696763.02_transit.svg)

## Who found it

- In the lists I searched, EPIC 210696763.01 was first listed by ProtoJeb21 on Zooniverse on 2017-05-25 (UTC, https://www.zooniverse.org/projects/ianc2/exoplanet-explorers/talk/821/323315?comment=573945); newly validated here. Also listed by shutcheon on Zooniverse, 2017-05-30 (UTC), https://www.zooniverse.org/projects/ianc2/exoplanet-explorers/talk/821/350062?comment=584538; Rizzuto et al. 2017, 2017-09-27 (UTC); Kruse et al. 2019, 2019-07-25 (UTC); 2 more in the star's record.
- In the lists I searched, EPIC 210696763.02 was first listed by ProtoJeb21 on Zooniverse on 2017-05-16 (UTC, https://www.zooniverse.org/projects/ianc2/exoplanet-explorers/talk/821/320198?comment=558947); newly validated here. Also listed by shutcheon on Zooniverse, 2017-05-30 (UTC), https://www.zooniverse.org/projects/ianc2/exoplanet-explorers/talk/821/350062?comment=584538; Rizzuto et al. 2017, 2017-09-27 (UTC); Kruse et al. 2019, 2019-07-25 (UTC); 2 more in the star's record.

A search of 52 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why these pass as planets

- K2 recorded 12 usable dips for EPIC 210696763.01 (period 3.64979 days). TESS could not show their recurrence. K2 recorded 8 usable dips for EPIC 210696763.02 (period 5.76745 days). TESS could not show their recurrence.
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.78 percent and 0.72 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .01: with public TRICERATOPS alone it would not pass (4.3 %); Gaia's limits on unseen companions bring it down.
- For .02: with public TRICERATOPS alone it would not pass (4.3 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- EPIC 210696763.01, [Kostov et al. (2019)](https://ui.adsabs.harvard.edu/abs/2019AJ....157..124K): their automated check calls the dip too weak.
- What I measure for EPIC 210696763.01: false-positive probability 0.78 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 10.9 sigma (`fpp_01.json`). All rules hold, also those for the strength of the signal.
- EPIC 210696763.02, [Kostov et al. (2019)](https://ui.adsabs.harvard.edu/abs/2019AJ....157..124K): their automated check calls the dip too weak.
- EPIC 210696763.02, [Rizzuto et al. (2017)](https://ui.adsabs.harvard.edu/abs/2017AJ....154..224R): the signal of 5.76 days is marginal, about 7 times the noise.
- What I measure for EPIC 210696763.02: false-positive probability 0.72 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 11.8 sigma (`fpp_02.json`). All rules hold, also those for the strength of the signal.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-210696763_TIC-26055820.json](EPIC-210696763_TIC-26055820.json).
- Public light-curve file list: [EPIC-210696763_TIC-26055820_light-curve-files.csv](EPIC-210696763_TIC-26055820_light-curve-files.csv).
- Folded light and transit tables: [EPIC-210696763.01_transit_folded_light.csv](EPIC-210696763.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-210696763.01_folded-light.csv](EPIC-210696763.01_folded-light.csv), [EPIC-210696763.01_transits.csv](EPIC-210696763.01_transits.csv), [EPIC-210696763.02_transit_folded_light.csv](EPIC-210696763.02_transit_folded_light.csv) (the numbers of the picture), [EPIC-210696763.02_folded-light.csv](EPIC-210696763.02_folded-light.csv), [EPIC-210696763.02_transits.csv](EPIC-210696763.02_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 210696763, TIC 26055820, Gaia DR3 and DR4 56684261115562880, 2MASS J03312030+1818584, WISE J033120.31+181858.0.
- Alternate spellings: EPIC-210696763, EPIC210696763, TIC-26055820, TIC26055820.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: corrected who first listed the signal; said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
