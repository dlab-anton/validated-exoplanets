# TOI-678: 2 statistically validated planets, .01 (11.3299 days), .91 (6.5623 days) (TIC 294395926)

> Updated on 2026-12-31: named refereed odds from published vetting tables.

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2026-12-31: says in the noise rule that the signal came from my own search.

> Updated on 2026-12-31: corrected who listed the signal first.

I first published these 2 planets around TOI-678 (TIC 294395926), 207 parsecs away one by one in December 2026 (DOIs below). Here I measure them again with one program; nothing here is a new discovery. TOI-678 (TIC 294395926), 207 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-678.01 | 11.32989 | 3.15 | 0.64 % | 0.15 % | 0.084 % | validated |
| TOI-678.91 | 6.56226 | 1.67 | 7.4 % | 1.8 % | 0.87 % | validated |

- TOI-678.01: first published on 2026-12-12, [10.5281/zenodo.25125197](https://doi.org/10.5281/zenodo.25125197); measured again with the current program. Period 11.32989 days then, 11.32989 days now; radius 3.16 Earth radii then, 3.15 Earth radii now.
- TOI-678.91: first published on 2026-12-12, [10.5281/zenodo.25125197](https://doi.org/10.5281/zenodo.25125197); measured again with the current program. Period 6.56226 days then, 6.56226 days now; radius 1.58 Earth radii then, 1.67 Earth radii now.

![Folded light and single transits of TOI-678.01, period 11.32989 days](TOI-678.01_transit.svg)

![Folded light and single transits of TOI-678.91, period 6.56226 days](TOI-678.91_transit.svg)

## Who found it

- In the lists I searched, TOI-678.01 was first listed by TESS project on 2019-05-06.
- In the lists I searched, TOI-678.91 was first listed by the TESS mission's own signal search, then the Bayesian Exoplanets catalogue on 2026-05-20, and again by Fraser on 2026-10-08 in Zenodo record 23249265.

Earlier work was searched on 2026-12-12, before the first publication on 2026-12-12 ([10.5281/zenodo.25125197](https://doi.org/10.5281/zenodo.25125197)).

## Why these pass as planets

- Public TESS light curves show 38 dips of TOI-678.01 (11.32989 days) and 60 dips of TOI-678.91 (6.56226 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.084 percent and 0.87 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .01: with public TRICERATOPS alone it would not pass (0.18 % for a neighbouring star); pixel images that exclude neighbouring stars bring it down.
- For .91: with public TRICERATOPS alone it would not pass (7.4 % and 2.6 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- TOI-678.91 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- Giacalone et al. (January 2021, TESS sectors 1 to 26) gave TOI-678.01 a false-positive probability of 0.12 (limit 0.015) and a nearby one of 0.0579 (limit 0.001). I use 15 newer TESS sectors (11 to 38 transits, signal-to-noise ratio 18.4 to 27.8), pixel images excluding 27 neighbours, and Gaia companion limits.
- TOI-678.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-678.01: false-positive probability 0.084 percent, nearby false-positive probability 0 percent, on-target probability 0.9997, signal-to-noise 27.8 sigma (`fpp_01.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-678_TIC-294395926.json](TOI-678_TIC-294395926.json).
- Public light-curve file list: [TOI-678_TIC-294395926_light-curve-files.csv](TOI-678_TIC-294395926_light-curve-files.csv).
- Folded light and transit tables: [TOI-678.01_transit_folded_light.csv](TOI-678.01_transit_folded_light.csv) (the numbers of the picture), [TOI-678.01_folded-light.csv](TOI-678.01_folded-light.csv), [TOI-678.01_transits.csv](TOI-678.01_transits.csv), [TOI-678.91_transit_folded_light.csv](TOI-678.91_transit_folded_light.csv) (the numbers of the picture), [TOI-678.91_folded-light.csv](TOI-678.91_folded-light.csv), [TOI-678.91_transits.csv](TOI-678.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-678, TIC 294395926, Gaia DR3 and DR4 5490097505810081024, 2MASS J07171942-5535536, WISE J071719.39-553552.9.
- Alternate spellings: TOI678, TIC-294395926, TIC294395926.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 6, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
