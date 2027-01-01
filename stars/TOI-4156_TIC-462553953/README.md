# TOI-4156.91: a statistically validated planet, 1.2 Earth radii, 1.1773 days (TIC 462553953)

> Updated on 2026-12-30: added known planets from NASA Exoplanet Archive.

> Updated on 2026-12-31: added known planets from NASA Exoplanet Archive.

> Updated on 2026-12-31: says in the noise rule that the signal came from my own search.

> Updated on 2026-12-31: corrected who listed the signal first.

I first published TOI-4156.91 on 2026-12-10 ([10.5281/zenodo.25034353](https://doi.org/10.5281/zenodo.25034353), December 2026). Here I measure it again with one program; it is not a new discovery. TOI-4156.91 is a statistically validated planet around TOI-4156 (TIC 462553953), 214 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-4156.91 | 1.17733 | 1.23 | 6.7 % | 2.4 % | 1.1 % | validated |

- TOI-4156.91: first published on 2026-12-10, [10.5281/zenodo.25034353](https://doi.org/10.5281/zenodo.25034353); measured again with the current program. Period 1.17733 days then, 1.17733 days now; radius 1.27 Earth radii then, 1.23 Earth radii now.

![Folded light and single transits of TOI-4156.91, period 1.17733 days](TOI-4156.91_transit.svg)

## Who found it

- In the lists I searched, TOI-4156.91 was first listed by the Bayesian Exoplanets catalogue on 2026-09-24.

Other planets of this star are already known: TOI-4156 b, 4.46 days (Lafarga et al. 2026); TOI-4156 c, 12.82 days (Lafarga et al. 2026).

Earlier work was searched on 2026-12-09, before the first publication on 2026-12-10 ([10.5281/zenodo.25034353](https://doi.org/10.5281/zenodo.25034353)).

## Why it passes as a planet

- Public TESS light curves show 298 repeating dips of TOI-4156.91 every 1.17733 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1.1 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (6.7 % and 0.28 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- TOI-4156.91 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.
- El-Badry et al. (2021) list a possible companion 59.969 arcseconds away. Gaia sees two separate stars. This pair alone cannot tell me whether another star is hidden.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-4156_TIC-462553953.json](TOI-4156_TIC-462553953.json).
- Public light-curve file list: [TOI-4156_TIC-462553953_light-curve-files.csv](TOI-4156_TIC-462553953_light-curve-files.csv).
- Folded light and transit tables: [TOI-4156.91_transit_folded_light.csv](TOI-4156.91_transit_folded_light.csv) (the numbers of the picture), [TOI-4156.91_folded-light.csv](TOI-4156.91_folded-light.csv), [TOI-4156.91_transits.csv](TOI-4156.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-4156, TIC 462553953, Gaia DR3 and DR4 1701162092688377984, 2MASS J15230753+7619542, WISE J152307.44+761954.6.
- Alternate spellings: TOI4156, TIC-462553953, TIC462553953.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 7, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
