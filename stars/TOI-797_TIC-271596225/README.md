# TOI-797: 2 statistically validated planets, .02 (4.1400 days), .03 (2.7310 days) (TIC 271596225)

> Updated on 2026-12-30: added known planets from NASA Exoplanet Archive.

> Updated on 2026-12-31: named refereed odds from published vetting tables.

> Updated on 2026-12-31: added known planets from NASA Exoplanet Archive.

I first published these 2 planets around TOI-797 (TIC 271596225), 56 parsecs away one by one in December 2026 (DOIs below). Here I measure them again with one program; nothing here is a new discovery. TOI-797 (TIC 271596225), 56 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | With the factor for several planets | Status |
|---|---|---|---|---|---|---|---|
| TOI-797.02 | 4.14001 | 1.37 | 22 % | 5.7 % | 4.6 % | 0.088 % | validated |
| TOI-797.03 | 2.73097 | 1.06 | 9.5 % | 1.54 % | 1.2 % | same | validated |

- TOI-797.02: first published on 2026-12-21, [10.5281/zenodo.25479244](https://doi.org/10.5281/zenodo.25479244); measured again with the current program. Period 4.14001 days then, 4.14001 days now; radius 1.35 Earth radii then, 1.37 Earth radii now.
- TOI-797.03: first published on 2026-12-21, [10.5281/zenodo.25479244](https://doi.org/10.5281/zenodo.25479244); measured again with the current program. Period 2.73097 days then, 2.73097 days now; radius 1.06 Earth radii then, 1.06 Earth radii now.

![Folded light and single transits of TOI-797.02, period 4.14001 days](TOI-797.02_transit.svg)

![Folded light and single transits of TOI-797.03, period 2.73097 days](TOI-797.03_transit.svg)

## Who found it

- In the lists I searched, TOI-797.02 was first listed by TESS project on 2019-06-14.
- In the lists I searched, TOI-797.03 was first listed by TESS project on 2021-07-08.

Another planet of this star is already known: TOI-797 b, 1.80 days (Collier et al. 2026).

Earlier work was searched on 2026-12-21, before the first publication on 2026-12-21 ([10.5281/zenodo.25479244](https://doi.org/10.5281/zenodo.25479244)).

## Why these pass as planets

- Public TESS light curves show 206 dips of TOI-797.02 (4.14001 days) and 319 dips of TOI-797.03 (2.73097 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.088 percent and 1.2 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Without the other planet around this star, TOI-797.02 would have a false-positive probability of 4.6 percent and would not pass validation.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .03: with public TRICERATOPS alone it would not pass (9.5 % and 0.82 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- TOI-797.03 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- Giacalone et al. (January 2021, TESS sectors 1 to 26) gave TOI-797.02 a false-positive probability of 0.51 (limit 0.015) and a nearby one of 0.0513 (limit 0.001). I use 30 newer TESS sectors (58 to 206 transits, signal-to-noise ratio 3.3 to 17.1), pixel images excluding 23 neighbours, Gaia companion limits, and the multi-planet factor of 54.
- TOI-797.03, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-797.03: false-positive probability 1.2 percent, nearby false-positive probability 0 percent, on-target probability 0.9973, signal-to-noise 15.9 sigma (`fpp_03.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-797_TIC-271596225.json](TOI-797_TIC-271596225.json).
- Public light-curve file list: [TOI-797_TIC-271596225_light-curve-files.csv](TOI-797_TIC-271596225_light-curve-files.csv).
- Folded light and transit tables: [TOI-797.02_transit_folded_light.csv](TOI-797.02_transit_folded_light.csv) (the numbers of the picture), [TOI-797.02_folded-light.csv](TOI-797.02_folded-light.csv), [TOI-797.02_transits.csv](TOI-797.02_transits.csv), [TOI-797.03_transit_folded_light.csv](TOI-797.03_transit_folded_light.csv) (the numbers of the picture), [TOI-797.03_folded-light.csv](TOI-797.03_folded-light.csv), [TOI-797.03_transits.csv](TOI-797.03_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-797, TIC 271596225, Gaia DR3 and DR4 5262540590756812032, 2MASS J07141480-7436089, WISE J071415.02-743610.4.
- Alternate spellings: TOI797, TIC-271596225, TIC271596225.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 6, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
