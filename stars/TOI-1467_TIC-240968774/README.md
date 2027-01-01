# TOI-1467.91: a statistically validated planet, 1.3 Earth radii, 3.1541 days (TIC 240968774)

> Updated on 2026-12-30: added known planets from NASA Exoplanet Archive.

> Updated on 2026-12-31: added known planets from NASA Exoplanet Archive.

> Updated on 2026-12-31: says in the noise rule that the signal came from my own search; tells the older motion error of Gaia beside the newest one, which decides.

> Updated on 2027-01-01: corrected who first listed the signal.

I first published TOI-1467.91 on 2026-12-06 ([10.5281/zenodo.24891547](https://doi.org/10.5281/zenodo.24891547), December 2026). Here I measure it again with one program; it is not a new discovery. TOI-1467.91 is a statistically validated planet around TOI-1467 (TIC 240968774), 38 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | With the factor for several planets | Status |
|---|---|---|---|---|---|---|---|
| TOI-1467.91 | 3.15413 | 1.30 | 13 % | 13 % | 13 % | 0.27 % | validated |

- TOI-1467.91: first published on 2026-12-06, [10.5281/zenodo.24891547](https://doi.org/10.5281/zenodo.24891547); measured again with the current program. Period 3.15414 days then, 3.15413 days now; radius 1.26 Earth radii then, 1.30 Earth radii now.

![Folded light and single transits of TOI-1467.91, period 3.15413 days](TOI-1467.91_transit.svg)

## Who found it

- In the lists I searched, TOI-1467.91 was first listed by Tschudi in arXiv:2607.23781 on 2026-07-26 (UTC); validated here again. Also listed by AClaybrook/tess-planet-candidates on GitHub, 2026-11-30 (UTC). eumemic/exoplanets on GitHub (2026), Brown in Zenodo record 23297362 (2026) and the TESS mission's own signal search detected the signal too.

Another planet of this star is already known: TOI-1467 b, 5.97 days (Mistry et al. 2024).

Earlier work was searched on 2026-12-06, before the first publication on 2026-12-06 ([10.5281/zenodo.24891547](https://doi.org/10.5281/zenodo.24891547)).

## Why it passes as a planet

- Public TESS light curves show 24 repeating dips of TOI-1467.91 every 3.15413 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.27 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Without the pixel-image check, nearby stars raise the chance of a nearby false positive to 25 percent, so TOI-1467.91 would not pass validation. Without the other planets around this star, TOI-1467.91 would have a false-positive probability of 13 percent and would not pass validation.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-1467_TIC-240968774.json](TOI-1467_TIC-240968774.json).
- Public light-curve file list: [TOI-1467_TIC-240968774_light-curve-files.csv](TOI-1467_TIC-240968774_light-curve-files.csv).
- Folded light and transit tables: [TOI-1467.91_transit_folded_light.csv](TOI-1467.91_transit_folded_light.csv) (the numbers of the picture), [TOI-1467.91_folded-light.csv](TOI-1467.91_folded-light.csv), [TOI-1467.91_transits.csv](TOI-1467.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-1467, TIC 240968774, Gaia DR3 and DR4 403141126645929728, 2MASS J01162733+4914017, WISE J011627.45+491400.0.
- Alternate spellings: TOI1467, TIC-240968774, TIC240968774.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: corrected who first listed the signal; said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
