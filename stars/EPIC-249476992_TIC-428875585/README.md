# EPIC 249476992: 2 statistically validated planets, .01 (7.9438 days), .91 (12.3294 days) (TIC 428875585)

> Updated on 2026-12-31: corrected which telescope recorded the dips.

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2026-12-31: says in the noise rule that the signal came from my own search.

> Updated on 2027-01-01: corrected who first listed the signal.

EPIC 249476992 (TIC 428875585), 311 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 249476992.01 | 7.94376 | 1.77 | 5.8 % | 2.3 % | 1.2 % | validated |
| EPIC 249476992.91 | 12.32939 | 2.88 | 1.51 % | 0.53 % | 0.31 % | validated |

![Folded light and single transits of EPIC 249476992.01, period 7.94376 days](EPIC-249476992.01_transit.svg)

![Folded light and single transits of EPIC 249476992.91, period 12.32939 days](EPIC-249476992.91_transit.svg)

## Who found it

- In the lists I searched, EPIC 249476992.01 was first listed by Vidar87 on Zooniverse on 2019-04-13 (UTC, https://www.zooniverse.org/projects/ianc2/exoplanet-explorers/talk/785/525706?comment=1000087); newly validated here. Also listed by Zink et al. 2021, 2021-09-06 (UTC); Berger et al. 2026.
- In the lists I searched, EPIC 249476992.91 was first listed by Dattilo et al. 2019.

A search of 52 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why these pass as planets

- K2 recorded 10 usable dips for EPIC 249476992.01 (period 7.94376 days). TESS could not show their recurrence. K2 recorded 5 usable dips for EPIC 249476992.91 (period 12.32939 days). TESS could not show their recurrence.
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1.2 percent and 0.31 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .01: with public TRICERATOPS alone it would not pass (5.8 %); Gaia's limits on unseen companions bring it down.
- For .91: with public TRICERATOPS alone it would not pass (1.51 %); Gaia's limits on unseen companions bring it down.
- EPIC 249476992.01 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- EPIC 249476992.01, [frantorres14/exoplanets-classification-nasa-space-apps-challenge](https://github.com/frantorres14/exoplanets-classification-nasa-space-apps-challenge): their classifier gives an 18.2 per cent chance of a false alarm.
- What I measure for EPIC 249476992.01: false-positive probability 1.2 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 15.4 sigma (`fpp_01.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-249476992_TIC-428875585.json](EPIC-249476992_TIC-428875585.json).
- Public light-curve file list: [EPIC-249476992_TIC-428875585_light-curve-files.csv](EPIC-249476992_TIC-428875585_light-curve-files.csv).
- Folded light and transit tables: [EPIC-249476992.01_transit_folded_light.csv](EPIC-249476992.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-249476992.01_folded-light.csv](EPIC-249476992.01_folded-light.csv), [EPIC-249476992.01_transits.csv](EPIC-249476992.01_transits.csv), [EPIC-249476992.91_transit_folded_light.csv](EPIC-249476992.91_transit_folded_light.csv) (the numbers of the picture), [EPIC-249476992.91_folded-light.csv](EPIC-249476992.91_folded-light.csv), [EPIC-249476992.91_transits.csv](EPIC-249476992.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 249476992, TIC 428875585, Gaia DR3 and DR4 6252309619373858688, 2MASS J15220802-2201453, WISE J152208.01-220145.3.
- Alternate spellings: EPIC-249476992, EPIC249476992, TIC-428875585, TIC428875585.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 6, updated 2027-01-01: corrected who first listed the signal; said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
