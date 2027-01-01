# KOI-1362.01: a statistically validated planet, 3.0 Earth radii, 20.5135 days (TIC 123316150)

> Updated on 2026-12-31: corrected which telescope recorded the dips.

KOI-1362.01 is a statistically validated planet around KOI-1362 (KIC 6837146, TIC 123316150), 848 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), Kepler and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| KOI-1362.01 | 20.51354 | 2.97 | 1.7 % | 1.2 % | 0.95 % | validated |

![Folded light and single transits of KOI-1362.01, period 20.51354 days](KOI-1362.01_transit.svg)

## Who found it

- In the lists I searched, KOI-1362.01 was first listed by Kepler project.

A search of 54 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Kepler recorded 54 usable dips for KOI-1362.01 (period 20.51354 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in Kepler light, 2 of 1343 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.95 percent. All 25 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Without the pixel-image check, KOI-1362.01 still has a false-positive probability of 0.9 percent and passes validation.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (1.7 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- KOI-1362.01, [The Kepler project's own table](https://exoplanetarchive.ipac.caltech.edu/docs/API_kepcandidate_columns.html): the dimming lies 4.42 arcseconds from the steady light centre.
- KOI-1362.01, [A synthetic classifier of Kepler candidates](https://zenodo.org/records/20557165): the score for a planet is low or unsure.
- KOI-1362.01, [Conza (2026)](https://zenodo.org/records/25624622): their score of 0.54 for a planet is unsure.
- KOI-1362.01, [Batalha et al. (2013)](https://ui.adsabs.harvard.edu/abs/2013ApJS..204...24B): their test found the centre of the light shifted 2.08 arcseconds south.
- KOI-1362.01, [Coughlin et al. (2016)](https://ui.adsabs.harvard.edu/abs/2016ApJS..224...12C): their automated check warned that the light sits off the listed star position.
- KOI-1362.01, [Thomas et al. (2025)](https://arxiv.org/abs/2509.04793): their study left this signal out for weak, shallow, flagged, or sparse dips.
- What I measure for KOI-1362.01: false-positive probability 0.95 percent, nearby false-positive probability 0 percent, on-target probability 0.9999, signal-to-noise 27.9 sigma (`fpp_01.json`). All rules hold, also those for the source of the light, the strength of the signal and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [KOI-1362_TIC-123316150.json](KOI-1362_TIC-123316150.json).
- Public light-curve file list: [KOI-1362_TIC-123316150_light-curve-files.csv](KOI-1362_TIC-123316150_light-curve-files.csv).
- Folded light and transit tables: [KOI-1362.01_transit_folded_light.csv](KOI-1362.01_transit_folded_light.csv) (the numbers of the picture), [KOI-1362.01_folded-light.csv](KOI-1362.01_folded-light.csv), [KOI-1362.01_transits.csv](KOI-1362.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: KOI-1362, KIC 6837146, TIC 123316150, Gaia DR3 and DR4 2104723713815048064, 2MASS J18462529+4223255.
- Alternate spellings: KOI1362, KIC-6837146, KIC6837146, TIC-123316150, TIC123316150.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, Kepler and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
