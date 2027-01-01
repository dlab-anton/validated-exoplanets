# EPIC 210495066.01: a statistically validated planet, 1.3 Earth radii, 3.7422 days (TIC 242993941)

> Updated on 2026-12-31: corrected which telescope recorded the dips.

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2027-01-01: corrected who first listed the signal.

EPIC 210495066.01 is a statistically validated planet around EPIC 210495066 (TIC 242993941), 139 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 210495066.01 | 3.74218 | 1.33 | 4.4 % | 1.6 % | 0.97 % | validated |

![Folded light and single transits of EPIC 210495066.01, period 3.74218 days](EPIC-210495066.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 210495066.01 was first listed by ProtoJeb21 on Zooniverse on 2017-05-21 (UTC, https://www.zooniverse.org/projects/ianc2/exoplanet-explorers/talk/821/320198?comment=569174); newly validated here. Also listed by Rodríguez Martínez et al. 2019, 2018-08-10 (UTC); Dattilo et al. 2019, 2019-03-25 (UTC); Kruse et al. 2019, 2019-07-25 (UTC); 2 more in the star's record.

A search of 51 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- K2 recorded 16 usable dips for EPIC 210495066.01 (period 3.74218 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.97 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (4.4 %); Gaia's limits on unseen companions bring it down.
- EPIC 210495066.01 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- EPIC 210495066.01, [Rodríguez Martínez et al. (2019)](https://doi.org/10.3847/1538-3881/ab3347): their test put the false-positive chance at 6.05 per cent.
- EPIC 210495066.01, [frantorres14/exoplanets-classification-nasa-space-apps-challenge](https://github.com/frantorres14/exoplanets-classification-nasa-space-apps-challenge): their classifier gave a 22.2 per cent false-positive chance in an unlabelled table.
- EPIC 210495066.01, [Rodríguez Martínez et al. (2019)](https://doi.org/10.3847/1538-3881/ab3347): their table reports a 6.05 per cent false-positive chance for this signal.
- What I measure for EPIC 210495066.01: false-positive probability 0.97 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 14.4 sigma (`fpp_01.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-210495066_TIC-242993941.json](EPIC-210495066_TIC-242993941.json).
- Public light-curve file list: [EPIC-210495066_TIC-242993941_light-curve-files.csv](EPIC-210495066_TIC-242993941_light-curve-files.csv).
- Folded light and transit tables: [EPIC-210495066.01_transit_folded_light.csv](EPIC-210495066.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-210495066.01_folded-light.csv](EPIC-210495066.01_folded-light.csv), [EPIC-210495066.01_transits.csv](EPIC-210495066.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 210495066, TIC 242993941, Gaia DR3 and DR4 39389802203960576, 2MASS J04011419+1519410, WISE J040114.22+151940.8.
- Alternate spellings: EPIC-210495066, EPIC210495066, TIC-242993941, TIC242993941.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: corrected who first listed the signal; said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
