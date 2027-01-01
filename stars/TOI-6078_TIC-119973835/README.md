# TOI-6078: 2 statistically validated planets, .01 (9.6705 days), .02 (25.0880 days) (TIC 119973835)

TOI-6078 (TIC 119973835), 69 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-6078.01 | 9.67054 | 2.13 | 5.9 % | 1.6 % | 1.2 % | validated |
| TOI-6078.02 | 25.08804 | 2.55 | 2 % | 0.42 % | 0.29 % | validated |

![Folded light and single transits of TOI-6078.01, period 9.67054 days](TOI-6078.01_transit.svg)

![Folded light and single transits of TOI-6078.02, period 25.08804 days](TOI-6078.02_transit.svg)

## Who found it

- In the lists I searched, TOI-6078.01 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user deen on 2021-03-18.
- In the lists I searched, TOI-6078.02 was first listed by ExoFOP user deen on 2021-03-18.

A search of 50 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why these pass as planets

- Public TESS light curves show 5 dips of TOI-6078.01 (9.67054 days) and 3 dips of TOI-6078.02 (25.08804 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1.2 percent and 0.29 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- For .01: with public TRICERATOPS alone it would not pass (5.9 %); Gaia's limits on unseen companions bring it down.
- For .02: with public TRICERATOPS alone it would not pass (2 %); Gaia's limits on unseen companions bring it down.
- TOI-6078.01 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- TOI-6078.01, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/): the signal is weak.
- TOI-6078.01, [ExoFOP user deen](https://exofop.ipac.caltech.edu/tess/): the first report rested on a single dip.
- TOI-6078.01, [Collier and Derfer (2026)](https://auto-fpp.com/): the odds of a false alarm lie close to the limit.
- TOI-6078.01, [Collier and Derfer (2026)](https://auto-fpp.com/): the odds of a false alarm came out above the limit.
- TOI-6078.01, [The TESS mission's own search](https://archive.stsci.edu/tess/bulk_downloads/bulk_downloads_tce.html): the centre of the light seemed to move away from the star.
- TOI-6078.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-6078.01: false-positive probability 1.2 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 10.9 sigma (`fpp_01.json`). All rules hold, also those for the source of the light, the strength of the signal and the odds.
- TOI-6078.02, [ExoFOP user deen](https://exofop.ipac.caltech.edu/tess/): the first report rested on a single dip.
- What I measure for TOI-6078.02: false-positive probability 0.29 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 11.5 sigma (`fpp_02.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-6078_TIC-119973835.json](TOI-6078_TIC-119973835.json).
- Public light-curve file list: [TOI-6078_TIC-119973835_light-curve-files.csv](TOI-6078_TIC-119973835_light-curve-files.csv).
- Folded light and transit tables: [TOI-6078.01_transit_folded_light.csv](TOI-6078.01_transit_folded_light.csv) (the numbers of the picture), [TOI-6078.01_folded-light.csv](TOI-6078.01_folded-light.csv), [TOI-6078.01_transits.csv](TOI-6078.01_transits.csv), [TOI-6078.02_transit_folded_light.csv](TOI-6078.02_transit_folded_light.csv) (the numbers of the picture), [TOI-6078.02_folded-light.csv](TOI-6078.02_folded-light.csv), [TOI-6078.02_transits.csv](TOI-6078.02_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-6078, TIC 119973835, Gaia DR3 and DR4 1198602059510241024, 2MASS J16125183+1618219, WISE J161251.84+161821.4.
- Alternate spellings: TOI6078, TIC-119973835, TIC119973835.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
