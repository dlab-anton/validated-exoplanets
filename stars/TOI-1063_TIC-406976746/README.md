# TOI-1063.01: a statistically validated planet, 2.5 Earth radii, 10.0665 days (TIC 406976746)

> Updated on 2026-12-30: added earlier doubt notes and measurements for TOI-1063.01.

> Updated on 2026-12-31: named refereed odds from published vetting tables.

TOI-1063.01 is a statistically validated planet around TOI-1063 (TIC 406976746), 61 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-1063.01 | 10.06654 | 2.48 | 2.1 % | 0.39 % | 0.29 % | validated |

![Folded light and single transits of TOI-1063.01, period 10.06654 days](TOI-1063.01_transit.svg)

## Who found it

- In the lists I searched, TOI-1063.01 was first listed by TESS project on 2019-08-16.

A search of 43 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 18 repeating dips of TOI-1063.01 every 10.06654 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.29 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.1 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- Giacalone et al. (January 2021, TESS sectors 1 to 26) gave TOI-1063.01 a false-positive probability of 0.03 (limit 0.015). I use 5 newer TESS sectors (5 to 18 transits, signal-to-noise ratio 10.5 to 21.8), pixel images excluding 31 neighbours, and Gaia companion limits.
- TOI-1063.01, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/): two stars share one TESS pixel.
- TOI-1063.01, [ExoMiner++ 2.0](https://zenodo.org/records/18355195): the score for a planet is low or unsure.
- TOI-1063.01, [Collier and Derfer (2026)](https://auto-fpp.com/): odd and even transits seemed unequally deep.
- TOI-1063.01, [The TESS mission's own search](https://archive.stsci.edu/tess/bulk_downloads/bulk_downloads_tce.html): the centre of the light seemed to move away from the star.
- What I measure for TOI-1063.01: false-positive probability 0.29 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 21.8 sigma (`fpp_01.json`). All rules hold, also those for odd and even transits, the source of the light and the odds.
- For TOI-1063.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io) noted: from the folded light alone, other causes came out above the limit. I measure false-positive probability 0.29 percent and nearby false-positive probability 0 percent, with pixel images and Gaia data added.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-1063_TIC-406976746.json](TOI-1063_TIC-406976746.json).
- Public light-curve file list: [TOI-1063_TIC-406976746_light-curve-files.csv](TOI-1063_TIC-406976746_light-curve-files.csv).
- Folded light and transit tables: [TOI-1063.01_transit_folded_light.csv](TOI-1063.01_transit_folded_light.csv) (the numbers of the picture), [TOI-1063.01_folded-light.csv](TOI-1063.01_folded-light.csv), [TOI-1063.01_transits.csv](TOI-1063.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-1063, TIC 406976746, Gaia DR3 and DR4 5771517717394679424, 2MASS J15221403-8303221, WISE J152213.56-830322.2.
- Alternate spellings: TOI1063, TIC-406976746, TIC406976746.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
