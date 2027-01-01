# EPIC 201239401.01: a statistically validated planet, 1.5 Earth radii, 0.9056 days (TIC 173147407)

> Updated on 2026-12-31: corrected which telescope recorded the dips.

I first published EPIC 201239401.01 on 2026-12-21 ([10.5281/zenodo.25493489](https://doi.org/10.5281/zenodo.25493489), December 2026). Here I measure it again with one program; it is not a new discovery. EPIC 201239401.01 is a statistically validated planet around EPIC 201239401 (TIC 173147407), 191 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 201239401.01 | 0.90564 | 1.50 | 3.5 % | 1.4 % | 0.83 % | validated |

- EPIC 201239401.01: first published on 2026-12-21, [10.5281/zenodo.25493489](https://doi.org/10.5281/zenodo.25493489); measured again with the current program. Period 0.90565 days then, 0.90564 days now; radius 1.44 Earth radii then, 1.50 Earth radii now.

![Folded light and single transits of EPIC 201239401.01, period 0.90564 days](EPIC-201239401.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 201239401.01 was first listed by Vanderburg et al. 2016.

Earlier work was searched on 2026-12-21, before the first publication on 2026-12-21 ([10.5281/zenodo.25493489](https://doi.org/10.5281/zenodo.25493489)).

## Why it passes as a planet

- K2 recorded 58 usable dips for EPIC 201239401.01 (period 0.90564 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.83 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (3.5 %); Gaia's limits on unseen companions bring it down.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-201239401_TIC-173147407.json](EPIC-201239401_TIC-173147407.json).
- Public light-curve file list: [EPIC-201239401_TIC-173147407_light-curve-files.csv](EPIC-201239401_TIC-173147407_light-curve-files.csv).
- Folded light and transit tables: [EPIC-201239401.01_transit_folded_light.csv](EPIC-201239401.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-201239401.01_folded-light.csv](EPIC-201239401.01_folded-light.csv), [EPIC-201239401.01_transits.csv](EPIC-201239401.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 201239401, TIC 173147407, Gaia DR3 and DR4 3793161154135363072, 2MASS J11321270-0322128, WISE J113212.69-032213.0.
- Alternate spellings: EPIC-201239401, EPIC201239401, TIC-173147407, TIC173147407.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
