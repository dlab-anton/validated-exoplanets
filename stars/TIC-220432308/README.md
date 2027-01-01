# TIC 220432308.92: a statistically validated planet, 2.0 Earth radii, 9.0950 days

> Updated on 2026-12-30: added known planets from NASA Exoplanet Archive.

> Updated on 2026-12-31: added known planets from NASA Exoplanet Archive.

> Updated on 2026-12-31: says in the noise rule that the signal came from my own search.

I first published TIC 220432308.92 on 2026-12-10 ([10.5281/zenodo.25074184](https://doi.org/10.5281/zenodo.25074184), December 2026). Here I measure it again with one program; it is not a new discovery. TIC 220432308.92 is a statistically validated planet around TIC 220432308, 345 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 220432308.92 | 9.09503 | 2.04 | 4.7 % | 1.8 % | 0.97 % | validated |

- TIC 220432308.92: first published on 2026-12-10, [10.5281/zenodo.25074184](https://doi.org/10.5281/zenodo.25074184); measured again with the current program. Period 9.09503 days then, 9.09503 days now; radius 2.35 Earth radii then, 2.04 Earth radii now.

![Folded light and single transits of TIC 220432308.92, period 9.09503 days](TIC-220432308.92_transit.svg)

## Who found it

- In the lists I searched, TIC 220432308.92 was first listed by Lafarga and co-authors in Zenodo record 19661443 on 2026-03-25.

Another planet of this star is already known: TIC 220432308 b, 3.33 days (Lastovka et al. 2026).

Earlier work was searched on 2026-12-10, before the first publication on 2026-12-10 ([10.5281/zenodo.25074184](https://doi.org/10.5281/zenodo.25074184)).

## Why it passes as a planet

- Public TESS light curves show 81 repeating dips of TIC 220432308.92 every 9.09503 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.97 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (4.7 % and 0.71 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- TIC 220432308.92 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.
- El-Badry et al. (2021) list a possible companion 52.204 arcseconds away. Gaia sees two separate stars. This pair alone cannot tell me whether another star is hidden.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-220432308.json](TIC-220432308.json).
- Public light-curve file list: [TIC-220432308_light-curve-files.csv](TIC-220432308_light-curve-files.csv).
- Folded light and transit tables: [TIC-220432308.92_transit_folded_light.csv](TIC-220432308.92_transit_folded_light.csv) (the numbers of the picture), [TIC-220432308.92_folded-light.csv](TIC-220432308.92_folded-light.csv), [TIC-220432308.92_transits.csv](TIC-220432308.92_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 220432308, Gaia DR3 and DR4 4761966339998878080, 2MASS J04530042-5923337, WISE J045300.38-592333.2, TYC 8516-01764-1.
- Alternate spellings: TIC-220432308, TIC220432308.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 6, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
