# EPIC 206049452.91: a statistically validated planet, 1.0 Earth radii, 6.9495 days (TIC 434095095)

> Updated on 2026-12-31: corrected which telescope recorded the dips.

> Updated on 2026-12-31: says in the noise rule that the signal came from my own search.

> Updated on 2026-12-31: wrote down that the star is listed in a wide pair.

EPIC 206049452.91 is a statistically validated planet around EPIC 206049452 (TIC 434095095), 161 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 206049452.91 | 6.94948 | 1.01 | 6.3 % | 2.4 % | 1.3 % | validated |

![Folded light and single transits of EPIC 206049452.91, period 6.94948 days](EPIC-206049452.91_transit.svg)

## Who found it

- In the lists I searched, EPIC 206049452.91 was first listed by Hidalgo Soto in a doctoral thesis of 2020 at the University of La Laguna, as a signal that is not confirmed.

A search of 52 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- K2 recorded 7 usable dips for EPIC 206049452.91 (period 6.94948 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1.3 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (6.3 %); Gaia's limits on unseen companions bring it down.
- EPIC 206049452.91 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- EPIC 206049452.91, [Dressing et al. (2017)](https://ui.adsabs.harvard.edu/abs/2017ApJ...836..167D): the infrared spectrum looks like that of a giant star.
- EPIC 206049452.91, [El-Badry et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021MNRAS.506.2269E): a second star moves with this one and shares its TESS pixel.
- What I measure for EPIC 206049452.91: false-positive probability 1.3 percent, nearby false-positive probability 0.00015 percent, on-target probability 0.9983, signal-to-noise 7.0 sigma (`fpp_91.json`). All rules hold, also those for the source of the light.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-206049452_TIC-434095095.json](EPIC-206049452_TIC-434095095.json).
- Public light-curve file list: [EPIC-206049452_TIC-434095095_light-curve-files.csv](EPIC-206049452_TIC-434095095_light-curve-files.csv).
- Folded light and transit tables: [EPIC-206049452.91_transit_folded_light.csv](EPIC-206049452.91_transit_folded_light.csv) (the numbers of the picture), [EPIC-206049452.91_folded-light.csv](EPIC-206049452.91_folded-light.csv), [EPIC-206049452.91_transits.csv](EPIC-206049452.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 206049452, TIC 434095095, Gaia DR3 and DR4 2600397436946836352, 2MASS J22180636-1326145, WISE J221806.38-132613.9.
- Alternate spellings: EPIC-206049452, EPIC206049452, TIC-434095095, TIC434095095.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 6, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
