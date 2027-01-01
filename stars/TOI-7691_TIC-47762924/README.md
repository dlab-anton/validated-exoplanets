# TOI-7691: 2 statistically validated planets, .01 (2.7045 days), .91 (0.8317 days) (TIC 47762924)

> Updated on 2026-12-31: says in the noise rule that the signal came from my own search.

> Updated on 2026-12-31: corrected who listed the signal first.

I first published these 2 planets around TOI-7691 (KIC 12678015, TIC 47762924), 125 parsecs away one by one in December 2026 (DOIs below). Here I measure them again with one program; nothing here is a new discovery. TOI-7691 (KIC 12678015, TIC 47762924), 125 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-7691.01 | 2.70450 | 2.99 | 5.1 % | 1.6 % | 0.8 % | validated |
| TOI-7691.91 | 0.83169 | 1.35 | 4.7 % | 1.1 % | 0.63 % | validated |

- TOI-7691.01: first published on 2026-12-10, [10.5281/zenodo.25039406](https://doi.org/10.5281/zenodo.25039406); measured again with the current program. Period 2.70450 days then, 2.70450 days now; radius 2.92 Earth radii then, 2.99 Earth radii now.
- TOI-7691.91: first published on 2026-12-10, [10.5281/zenodo.25039406](https://doi.org/10.5281/zenodo.25039406); measured again with the current program. Period 0.83169 days then, 0.83169 days now; radius 1.27 Earth radii then, 1.35 Earth radii now.

![Folded light and single transits of TOI-7691.01, period 2.70450 days](TOI-7691.01_transit.svg)

![Folded light and single transits of TOI-7691.91, period 0.83169 days](TOI-7691.91_transit.svg)

## Who found it

- In the lists I searched, TOI-7691.01 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user montalto on 2022-10-20.
- TOI-7691.91 was not in any public candidate list I searched.

Earlier work was searched on 2026-12-09, before the first publication on 2026-12-10 ([10.5281/zenodo.25039406](https://doi.org/10.5281/zenodo.25039406)).

## Why these pass as planets

- Public TESS light curves show 107 dips of TOI-7691.01 (2.70450 days) and 416 dips of TOI-7691.91 (0.83169 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.8 percent and 0.63 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- For .01: with public TRICERATOPS alone it would not pass (5.1 %); Gaia's limits on unseen companions bring it down.
- For .91: with public TRICERATOPS alone it would not pass (4.7 % and 0.94 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- TOI-7691.01 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- TOI-7691.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-7691.01: false-positive probability 0.8 percent, nearby false-positive probability 0 percent, on-target probability 0.9991, signal-to-noise 16.1 sigma (`fpp_01.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-7691_TIC-47762924.json](TOI-7691_TIC-47762924.json).
- Public light-curve file list: [TOI-7691_TIC-47762924_light-curve-files.csv](TOI-7691_TIC-47762924_light-curve-files.csv).
- Folded light and transit tables: [TOI-7691.01_transit_folded_light.csv](TOI-7691.01_transit_folded_light.csv) (the numbers of the picture), [TOI-7691.01_folded-light.csv](TOI-7691.01_folded-light.csv), [TOI-7691.01_transits.csv](TOI-7691.01_transits.csv), [TOI-7691.91_transit_folded_light.csv](TOI-7691.91_transit_folded_light.csv) (the numbers of the picture), [TOI-7691.91_folded-light.csv](TOI-7691.91_folded-light.csv), [TOI-7691.91_transits.csv](TOI-7691.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-7691, KIC 12678015, TIC 47762924, Gaia DR3 and DR4 2145443817709801728, 2MASS J18403675+5152544.
- Alternate spellings: TOI7691, KIC-12678015, KIC12678015, TIC-47762924, TIC47762924.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
