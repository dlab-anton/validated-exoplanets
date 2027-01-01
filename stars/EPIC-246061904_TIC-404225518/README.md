# EPIC 246061904: 2 statistically validated planets, .01 (7.0841 days), .91 (3.3948 days) (TIC 404225518)

> Updated on 2026-12-31: corrected which telescope recorded the dips.

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2026-12-31: checked candidate listings, known planets and dip descriptions.

> Updated on 2027-01-01: corrected who first listed the signal.

> Updated on 2027-01-01: corrected who first listed the signal.

EPIC 246061904 (TIC 404225518), 308 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 246061904.01 | 7.08410 | 3.85 | 1.3 % | 0.4 % | 0.22 % | validated |
| EPIC 246061904.91 | 3.39477 | 1.95 | 3.1 % | 1.1 % | 0.61 % | validated |

![Folded light and single transits of EPIC 246061904.01, period 7.08410 days](EPIC-246061904.01_transit.svg)

![Folded light and single transits of EPIC 246061904.91, period 3.39477 days](EPIC-246061904.91_transit.svg)

## Who found it

- In the lists I searched, EPIC 246061904.01 was first listed by zoo3hans on Zooniverse on 2018-05-18 (UTC, https://www.zooniverse.org/projects/ianc2/exoplanet-explorers/talk/785/520039?comment=1057181); newly validated here. Also listed by Dattilo et al. 2019, 2019-03-25 (UTC); Zink et al. 2021, 2021-09-06 (UTC); Berger et al. 2026.
- In the lists I searched, EPIC 246061904.91 was first listed by Vidar87 on Zooniverse on 2018-04-04 (UTC, https://www.zooniverse.org/projects/ianc2/exoplanet-explorers/talk/785/520039?comment=986463); newly validated here.

A search of 52 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why these pass as planets

- TESS recorded 5 usable dips and K2 recorded 6 usable dips for EPIC 246061904.01 (period 7.08410 days). K2 recorded 13 usable dips for EPIC 246061904.91 (period 3.39477 days). TESS could not show their recurrence.
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.22 percent and 0.61 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Without the pixel-image check, false-positive probabilities rise to 11 percent, so EPIC 246061904.01 would not pass validation.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .91: with public TRICERATOPS alone it would not pass (3.1 % and 0.34 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- EPIC 246061904.01, [frantorres14/exoplanets-classification-nasa-space-apps-challenge](https://github.com/frantorres14/exoplanets-classification-nasa-space-apps-challenge): their classifier assigns an inferred false-positive chance of 26 per cent.
- EPIC 246061904.01, [MobinX/nasa-tabnet-exoplanet](https://github.com/MobinX/nasa-tabnet-exoplanet): their classifier gives both signals a false-positive chance of 9.2 per cent.
- What I measure for EPIC 246061904.01: false-positive probability 0.22 percent, nearby false-positive probability 0 percent, on-target probability 0.9992, signal-to-noise 47.5 sigma (`fpp_01.json`). All rules hold, also those for the odds.
- EPIC 246061904.91, [MobinX/nasa-tabnet-exoplanet](https://github.com/MobinX/nasa-tabnet-exoplanet): their classifier gives both signals a false-positive chance of 9.2 per cent.
- What I measure for EPIC 246061904.91: false-positive probability 0.61 percent, nearby false-positive probability 0 percent, signal-to-noise 15.0 sigma (`fpp_91.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-246061904_TIC-404225518.json](EPIC-246061904_TIC-404225518.json).
- Public light-curve file list: [EPIC-246061904_TIC-404225518_light-curve-files.csv](EPIC-246061904_TIC-404225518_light-curve-files.csv).
- Folded light and transit tables: [EPIC-246061904.01_transit_folded_light.csv](EPIC-246061904.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-246061904.01_folded-light.csv](EPIC-246061904.01_folded-light.csv), [EPIC-246061904.01_transits.csv](EPIC-246061904.01_transits.csv), [EPIC-246061904.91_transit_folded_light.csv](EPIC-246061904.91_transit_folded_light.csv) (the numbers of the picture), [EPIC-246061904.91_folded-light.csv](EPIC-246061904.91_folded-light.csv), [EPIC-246061904.91_transits.csv](EPIC-246061904.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 246061904, TIC 404225518, Gaia DR3 and DR4 2607472175796097920, 2MASS J23041014-0758567, WISE J230410.17-075856.9.
- Alternate spellings: EPIC-246061904, EPIC246061904, TIC-404225518, TIC404225518.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 6, updated 2027-01-01: corrected who first listed the signal; said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
