# TIC 52005579.91: a statistically validated planet, 0.7 Earth radii, 9.6478 days

> Updated on 2026-12-30: added known planets from NASA Exoplanet Archive.

> Updated on 2026-12-31: added known planets from NASA Exoplanet Archive.

> Updated on 2026-12-31: says in the noise rule that the signal came from my own search.

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2027-01-01: corrected who first listed the signal.

I first published Gliese 12.02 (TIC 52005579.91) on 2026-12-10 ([10.5281/zenodo.25051339](https://doi.org/10.5281/zenodo.25051339), December 2026). Here I measure it again with one program; it is not a new discovery. TIC 52005579.91 is a statistically validated planet around TIC 52005579, 12 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 52005579.91 | 9.64784 | 0.70 | 8.7 % | 1.52 % | 1.3 % | validated |

- TIC 52005579.91: first published on 2026-12-10, [10.5281/zenodo.25051339](https://doi.org/10.5281/zenodo.25051339); measured again with the current program. Period 9.64785 days then, 9.64784 days now; radius 0.65 Earth radii then, 0.70 Earth radii now.

![Folded light and single transits of TIC 52005579.91, period 9.64784 days](TIC-52005579.91_transit.svg)

## Who found it

- In the lists I searched, TIC 52005579.91 was first listed by me on 2026-12-10. AClaybrook put it on a watchlist on 2026-12-13. Daniel in Zenodo record 25210788 cited my paper on 2026-12-14.

Another planet of this star is already known: Gliese 12 b, 12.76 days (Kuzuhara et al. 2024).

Earlier work was searched on 2026-12-10, before the first publication on 2026-12-10 ([10.5281/zenodo.25051339](https://doi.org/10.5281/zenodo.25051339)).

## Why it passes as a planet

- Public TESS light curves show 10 repeating dips of TIC 52005579.91 every 9.64784 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1.3 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (8.7 %); Gaia's limits on unseen companions bring it down.
- TIC 52005579.91 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-52005579.json](TIC-52005579.json).
- Public light-curve file list: [TIC-52005579_light-curve-files.csv](TIC-52005579_light-curve-files.csv).
- Folded light and transit tables: [TIC-52005579.91_transit_folded_light.csv](TIC-52005579.91_transit_folded_light.csv) (the numbers of the picture), [TIC-52005579.91_folded-light.csv](TIC-52005579.91_folded-light.csv), [TIC-52005579.91_transits.csv](TIC-52005579.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 52005579, TOI-6251, GJ 12, Gaia DR3 and DR4 2768048564768256512, 2MASS J00154919+1333218.
- Alternate spellings: TIC-52005579, TIC52005579, TOI6251.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 7, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
