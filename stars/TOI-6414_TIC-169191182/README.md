# TOI-6414.01: a statistically validated planet, 4.9 Earth radii, 17.7608 days (TIC 169191182)

> Updated on 2026-12-31: wrote down that the star is listed in a wide pair.

TOI-6414.01 is a statistically validated planet around TOI-6414 (TIC 169191182), 239 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-6414.01 | 17.76081 | 4.92 | 4 % | 1.6 % | 0.86 % | validated |

![Folded light and single transits of TOI-6414.01, period 17.76081 days](TOI-6414.01_transit.svg)

## Who found it

- In the lists I searched, TOI-6414.01 was first listed by TESS project on 2023-05-03.

A search of 50 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 8 repeating dips of TOI-6414.01 every 17.76081 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.86 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (4 %); Gaia's limits on unseen companions bring it down.
- TOI-6414.01 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- TOI-6414.01, [Collier and Derfer (2026)](https://auto-fpp.com/): the odds of a false alarm came out above the limit.
- TOI-6414.01, [Machine-learned rankings of open TESS candidates](https://zenodo.org/records/25532749): the score for a planet is low or unsure.
- TOI-6414.01, [The TESS mission's own search](https://archive.stsci.edu/tess/bulk_downloads/bulk_downloads_tce.html): in one sector the centre of the light seemed to move.
- TOI-6414.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- TOI-6414.01, [El-Badry et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021MNRAS.506.2269E): another star 781 arcseconds away seems to move with this one, but by their measure it may be chance (1.1, likely pairs stay below 0.1).
- What I measure for TOI-6414.01: false-positive probability 0.86 percent, nearby false-positive probability 0 percent, on-target probability 0.9977, signal-to-noise 23.1 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-6414_TIC-169191182.json](TOI-6414_TIC-169191182.json).
- Public light-curve file list: [TOI-6414_TIC-169191182_light-curve-files.csv](TOI-6414_TIC-169191182_light-curve-files.csv).
- Folded light and transit tables: [TOI-6414.01_transit_folded_light.csv](TOI-6414.01_transit_folded_light.csv) (the numbers of the picture), [TOI-6414.01_folded-light.csv](TOI-6414.01_folded-light.csv), [TOI-6414.01_transits.csv](TOI-6414.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-6414, TIC 169191182, Gaia DR3 and DR4 3072976365018161536, 2MASS J08290941-0206597, WISE J082909.38-020659.9.
- Alternate spellings: TOI6414, TIC-169191182, TIC169191182.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
