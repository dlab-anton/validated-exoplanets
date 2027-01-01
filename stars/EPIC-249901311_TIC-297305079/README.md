# EPIC 249901311.01: a statistically validated planet, 1.6 Earth radii, 0.8018 days (TIC 297305079)

> Updated on 2026-12-31: corrected which telescope recorded the dips.

> Updated on 2026-12-31: corrected who listed the signal first.

I first published EPIC 249901311.01 on 2026-12-21 ([10.5281/zenodo.25501910](https://doi.org/10.5281/zenodo.25501910), December 2026). Here I measure it again with one program; it is not a new discovery. EPIC 249901311.01 is a statistically validated planet around EPIC 249901311 (TIC 297305079), 130 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 249901311.01 | 0.80180 | 1.65 | 7.3 % | 2.2 % | 1.2 % | validated |

- EPIC 249901311.01: first published on 2026-12-21, [10.5281/zenodo.25501910](https://doi.org/10.5281/zenodo.25501910); measured again with the current program. Period 0.80181 days then, 0.80180 days now; radius 1.59 Earth radii then, 1.65 Earth radii now.

![Folded light and single transits of EPIC 249901311.01, period 0.80180 days](EPIC-249901311.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 249901311.01 was first listed by Dattilo et al. 2019.

Earlier work was searched on 2026-12-21, before the first publication on 2026-12-21 ([10.5281/zenodo.25501910](https://doi.org/10.5281/zenodo.25501910)).

## Why it passes as a planet

- K2 recorded 43 usable dips for EPIC 249901311.01 (period 0.80180 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1.2 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (7.3 %); Gaia's limits on unseen companions bring it down.
- EPIC 249901311.01 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-249901311_TIC-297305079.json](EPIC-249901311_TIC-297305079.json).
- Public light-curve file list: [EPIC-249901311_TIC-297305079_light-curve-files.csv](EPIC-249901311_TIC-297305079_light-curve-files.csv).
- Folded light and transit tables: [EPIC-249901311.01_transit_folded_light.csv](EPIC-249901311.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-249901311.01_folded-light.csv](EPIC-249901311.01_folded-light.csv), [EPIC-249901311.01_transits.csv](EPIC-249901311.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 249901311, TIC 297305079, Gaia DR3 and DR4 6264577729596323200, 2MASS J15321486-1637226, WISE J153214.81-163722.4.
- Alternate spellings: EPIC-249901311, EPIC249901311, TIC-297305079, TIC297305079.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
