# EPIC 248782482.01: a statistically validated planet, 1.3 Earth radii, 16.2339 days (TIC 349987359)

> Updated on 2026-12-31: corrected which telescope recorded the dips.

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2026-12-31: wrote down that the star is listed in a wide pair.

EPIC 248782482.01 is a statistically validated planet around EPIC 248782482 (TIC 349987359), 62 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 248782482.01 | 16.23389 | 1.32 | 3.9 % | 0.75 % | 0.54 % | validated |

![Folded light and single transits of EPIC 248782482.01, period 16.23389 days](EPIC-248782482.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 248782482.01 was first listed by Dattilo et al. 2019.

A search of 52 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- K2 recorded three usable dips 16.2339 days apart. TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.54 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (3.9 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- EPIC 248782482.01, [Castro González et al. (2020)](https://doi.org/10.1093/mnras/staa2353): a magnitude 19.77 neighbouring star was not ruled out, and the signal is weak.
- EPIC 248782482.01, [Castro González et al. (2020)](https://doi.org/10.1093/mnras/staa2353): a magnitude 19.77 neighbouring star in the same pixels was not ruled out.
- EPIC 248782482.01, [frantorres14/exoplanets-classification-nasa-space-apps-challenge](https://github.com/frantorres14/exoplanets-classification-nasa-space-apps-challenge): their classifier gives an inferred false-positive chance of 15.5 per cent.
- EPIC 248782482.01, [Lu et al. (2019)](https://ui.adsabs.harvard.edu/abs/2019ApJS..243...28L): their study lists the star about 24 per cent smaller, affecting the planet's size.
- EPIC 248782482.01, [ogienet/marion-survey](https://github.com/ogienet/marion-survey): their search listed double the period at 32.47 days, with unlabelled values.
- EPIC 248782482.01, [Castro González et al. (2020)](https://doi.org/10.1093/mnras/staa2353): a magnitude 19.77 star inside the same pixels made them hold back validation.
- EPIC 248782482.01, [Castro González et al. (2020)](https://doi.org/10.1093/mnras/staa2353): they held back validation because a magnitude 19.77 star lay in the same pixels.
- EPIC 248782482.01, [El-Badry et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021MNRAS.506.2269E): another star 26 arcseconds away moves with this one.
- What I measure for EPIC 248782482.01: false-positive probability 0.54 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 8.2 sigma (`fpp_01.json`). All rules hold, also those for the source of the light, the strength of the signal and the period.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-248782482_TIC-349987359.json](EPIC-248782482_TIC-349987359.json).
- Public light-curve file list: [EPIC-248782482_TIC-349987359_light-curve-files.csv](EPIC-248782482_TIC-349987359_light-curve-files.csv).
- Folded light and transit tables: [EPIC-248782482.01_transit_folded_light.csv](EPIC-248782482.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-248782482.01_folded-light.csv](EPIC-248782482.01_folded-light.csv), [EPIC-248782482.01_transits.csv](EPIC-248782482.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 248782482, TIC 349987359, Gaia DR3 and DR4 3877133674646798464, 2MASS J10173214+1015383, WISE J101732.22+101537.8.
- Alternate spellings: EPIC-248782482, EPIC248782482, TIC-349987359, TIC349987359.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
