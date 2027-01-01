# EPIC 210678858: 2 statistically validated planets, .01 (31.3568 days), .02 (14.8490 days) (TIC 25958209)

> Updated on 2026-12-31: corrected which telescope recorded the dips.

EPIC 210678858 (TIC 25958209), 219 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 210678858.01 | 31.35680 | 3.41 | 0.68 % | 0.21 % | 0.11 % | validated |
| EPIC 210678858.02 | 14.84898 | 2.46 | 1.7 % | 0.56 % | 0.34 % | validated |

![Folded light and single transits of EPIC 210678858.01, period 31.35680 days](EPIC-210678858.01_transit.svg)

![Folded light and single transits of EPIC 210678858.02, period 14.84898 days](EPIC-210678858.02_transit.svg)

## Who found it

- In the lists I searched, EPIC 210678858.01 was first listed by Kruse et al. 2019.
- In the lists I searched, EPIC 210678858.02 was first listed by Kruse et al. 2019.

A search of 51 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO and Gemini did not answer on 2026-12-29.

## Why these pass as planets

- TESS recorded one usable dip and K2 recorded two usable dips for EPIC 210678858.01 (period 31.35680 days). K2 recorded 5 usable dips for EPIC 210678858.02 (period 14.84898 days). TESS could not show their recurrence.
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.11 percent and 0.34 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Without the pixel-image check, EPIC 210678858.01 still has a false-positive probability of 0.075 percent and passes validation.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .02: with public TRICERATOPS alone it would not pass (1.7 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- EPIC 210678858.01, [Armstrong et al. (2016)](https://ui.adsabs.harvard.edu/abs/2016MNRAS.456.2260A): an automated guess calls the light curve that of two stars, with a chance of 0.42.
- EPIC 210678858.01, [Zinn et al. (2020)](https://ui.adsabs.harvard.edu/abs/2020ApJS..251...23Z): one row of the table gives this star the numbers of a giant, at the coordinates of another star.
- EPIC 210678858.01, [The International Variable Star Index](https://www.aavso.org/vsx/): the star is listed as eclipsing in 18.90 days, which is not the period of a transit here.
- What I measure for EPIC 210678858.01: false-positive probability 0.11 percent, nearby false-positive probability 0 percent, on-target probability 0.9992, signal-to-noise 35.9 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the period.
- EPIC 210678858.02, [Armstrong et al. (2016)](https://ui.adsabs.harvard.edu/abs/2016MNRAS.456.2260A): an automated guess calls the light curve that of two stars, with a chance of 0.42.
- EPIC 210678858.02, [Zinn et al. (2020)](https://ui.adsabs.harvard.edu/abs/2020ApJS..251...23Z): one row of the table gives this star the numbers of a giant, at the coordinates of another star.
- EPIC 210678858.02, [The International Variable Star Index](https://www.aavso.org/vsx/): the star is listed as eclipsing in 18.90 days, which is not the period of a transit here.
- What I measure for EPIC 210678858.02: false-positive probability 0.34 percent, nearby false-positive probability 0 percent, on-target probability 0.9998, signal-to-noise 25.6 sigma (`fpp_02.json`). All rules hold, also those for the source of the light and the period.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-210678858_TIC-25958209.json](EPIC-210678858_TIC-25958209.json).
- Public light-curve file list: [EPIC-210678858_TIC-25958209_light-curve-files.csv](EPIC-210678858_TIC-25958209_light-curve-files.csv).
- Folded light and transit tables: [EPIC-210678858.01_transit_folded_light.csv](EPIC-210678858.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-210678858.01_folded-light.csv](EPIC-210678858.01_folded-light.csv), [EPIC-210678858.01_transits.csv](EPIC-210678858.01_transits.csv), [EPIC-210678858.02_transit_folded_light.csv](EPIC-210678858.02_transit_folded_light.csv) (the numbers of the picture), [EPIC-210678858.02_folded-light.csv](EPIC-210678858.02_folded-light.csv), [EPIC-210678858.02_transits.csv](EPIC-210678858.02_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 210678858, TIC 25958209, Gaia DR3 and DR4 55913881421161472, 2MASS J03261169+1803599, WISE J032611.72+180359.8.
- Alternate spellings: EPIC-210678858, EPIC210678858, TIC-25958209, TIC25958209.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
