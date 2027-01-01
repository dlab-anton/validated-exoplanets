# EPIC 212422536: 2 statistically validated planets, .01 (15.7084 days), .02 (9.8872 days) (TIC 357447277)

> Updated on 2026-12-31: corrected which telescope recorded the dips.

I first published these 2 planets around EPIC 212422536 (TIC 357447277), 292 parsecs away one by one in December 2026 (DOIs below). Here I measure them again with one program; nothing here is a new discovery. EPIC 212422536 (TIC 357447277), 292 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 212422536.01 | 15.70840 | 2.01 | 3.5 % | 1.4 % | 0.89 % | validated |
| EPIC 212422536.02 | 9.88717 | 1.56 | 5.5 % | 2.3 % | 1.4 % | validated |

- EPIC 212422536.01: first published on 2026-12-21, [10.5281/zenodo.25473576](https://doi.org/10.5281/zenodo.25473576); measured again with the current program. Period 15.70792 days then, 15.70840 days now; radius 2.14 Earth radii then, 2.01 Earth radii now.
- EPIC 212422536.02: first published on 2026-12-21, [10.5281/zenodo.25473576](https://doi.org/10.5281/zenodo.25473576); measured again with the current program. Period 9.88800 days then, 9.88717 days now; radius 1.64 Earth radii then, 1.56 Earth radii now.

![Folded light and single transits of EPIC 212422536.01, period 15.70840 days](EPIC-212422536.01_transit.svg)

![Folded light and single transits of EPIC 212422536.02, period 9.88717 days](EPIC-212422536.02_transit.svg)

## Who found it

- In the lists I searched, EPIC 212422536.01 was first listed by Kruse et al. 2019.
- In the lists I searched, EPIC 212422536.02 was first listed by Kruse et al. 2019.

Earlier work was searched on 2026-12-21, before the first publication on 2026-12-21 ([10.5281/zenodo.25473576](https://doi.org/10.5281/zenodo.25473576)).

## Why these pass as planets

- K2 recorded 5 usable dips for EPIC 212422536.01 (period 15.70840 days). TESS could not show their recurrence. K2 recorded 7 usable dips for EPIC 212422536.02 (period 9.88717 days). TESS could not show their recurrence.
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.89 percent and 1.4 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .01: with public TRICERATOPS alone it would not pass (3.5 %); Gaia's limits on unseen companions bring it down.
- For .02: with public TRICERATOPS alone it would not pass (5.5 %); Gaia's limits on unseen companions bring it down.
- EPIC 212422536.02 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-212422536_TIC-357447277.json](EPIC-212422536_TIC-357447277.json).
- Public light-curve file list: [EPIC-212422536_TIC-357447277_light-curve-files.csv](EPIC-212422536_TIC-357447277_light-curve-files.csv).
- Folded light and transit tables: [EPIC-212422536.01_transit_folded_light.csv](EPIC-212422536.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-212422536.01_folded-light.csv](EPIC-212422536.01_folded-light.csv), [EPIC-212422536.01_transits.csv](EPIC-212422536.01_transits.csv), [EPIC-212422536.02_transit_folded_light.csv](EPIC-212422536.02_transit_folded_light.csv) (the numbers of the picture), [EPIC-212422536.02_folded-light.csv](EPIC-212422536.02_folded-light.csv), [EPIC-212422536.02_transits.csv](EPIC-212422536.02_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 212422536, TIC 357447277, Gaia DR3 and DR4 3608334589536194304, 2MASS J13212583-1424233, WISE J132125.79-142423.3.
- Alternate spellings: EPIC-212422536, EPIC212422536, TIC-357447277, TIC357447277.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
