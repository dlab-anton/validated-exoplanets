# TOI-7078.01: a statistically validated planet, 5.2 Earth radii, 6.3962 days (TIC 233266582)

> Updated on 2026-12-31: wrote down that the star is listed in a wide pair.

TOI-7078.01 is a statistically validated planet around TOI-7078 (TIC 233266582), 423 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-7078.01 | 6.39623 | 5.20 | 18 % | 1.2 % | 0.7 % | validated |

![Folded light and single transits of TOI-7078.01, period 6.39623 days](TOI-7078.01_transit.svg)

## Who found it

- In the lists I searched, TOI-7078.01 was first listed by TESS project on 2024-10-24.

A search of 49 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 38 repeating dips of TOI-7078.01 every 6.39623 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images rule out 47 of 49 nearby stars as the source of the dip. The false-positive probability counts the others.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.7 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (18 % and 16 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-7078.01, [Edwards (2026)](https://zenodo.org/records/24212168): the star sits 0.44 magnitudes above the main sequence.
- TOI-7078.01, [Edwards (2026)](https://zenodo.org/records/24212168): the star is 0.44 magnitudes brighter than the main sequence at its colour.
- TOI-7078.01, [Edwards (2026)](https://zenodo.org/records/24212168): their check weakens the signal because the star is unusually bright.
- TOI-7078.01, [Edwards (2026)](https://zenodo.org/records/24212168): their Gaia flag marks the host star as a possible double star.
- TOI-7078.01, [Machine-learned rankings of open TESS candidates](https://zenodo.org/records/25532749): the score for a planet is low or unsure.
- TOI-7078.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): a neighbouring star is close enough to be the source of the dip.
- TOI-7078.01, [Edwards (2026)](https://zenodo.org/records/24212167): the star sits 0.44 magnitudes above the main sequence (0.38 after extinction), flagged possible binary.
- TOI-7078.01, [ad_astra](https://github.com/mariyaholic/ad_astra): an automated check came to no result or did not find the signal again.
- TOI-7078.01, [Edwards (2026)](https://zenodo.org/records/24212168): their unlabelled table lists values summing to 7.79 per cent, inferred as nearby false-positive odds.
- TOI-7078.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, two stars that eclipse each other came out more likely than a planet.
- TOI-7078.01, [El-Badry et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021MNRAS.506.2269E): another star 149 arcseconds away seems to move with this one, but by their measure it may be chance (0.67, likely pairs stay below 0.1).
- What I measure for TOI-7078.01: false-positive probability 0.7 percent, nearby false-positive probability 8.9e-10 percent, on-target probability 0.9925, signal-to-noise 18.2 sigma (`fpp_01.json`). All rules hold, also those for the source of the light, the strength of the signal and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-7078_TIC-233266582.json](TOI-7078_TIC-233266582.json).
- Public light-curve file list: [TOI-7078_TIC-233266582_light-curve-files.csv](TOI-7078_TIC-233266582_light-curve-files.csv).
- Folded light and transit tables: [TOI-7078.01_transit_folded_light.csv](TOI-7078.01_transit_folded_light.csv) (the numbers of the picture), [TOI-7078.01_folded-light.csv](TOI-7078.01_folded-light.csv), [TOI-7078.01_transits.csv](TOI-7078.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-7078, TIC 233266582, Gaia DR3 and DR4 2233818576623275520, 2MASS J19590824+5458162, WISE J195908.22+545815.9.
- Alternate spellings: TOI7078, TIC-233266582, TIC233266582.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
