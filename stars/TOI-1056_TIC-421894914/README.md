# TOI-1056.01: a statistically validated planet, 2.5 Earth radii, 5.3080 days (TIC 421894914)

> Updated on 2026-12-31: named refereed odds from published vetting tables.

TOI-1056.01 is a statistically validated planet around TOI-1056 (TIC 421894914), 167 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-1056.01 | 5.30797 | 2.51 | 1.3 % | 0.41 % | 0.2 % | validated |

![Folded light and single transits of TOI-1056.01, period 5.30797 days](TOI-1056.01_transit.svg)

## Who found it

- In the lists I searched, TOI-1056.01 was first listed by TESS project on 2019-08-16.

A search of 42 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, DataCite, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 35 repeating dips of TOI-1056.01 every 5.30797 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.2 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- Giacalone et al. (January 2021, TESS sectors 1 to 26) gave TOI-1056.01 a false-positive probability of 0.16 (limit 0.015) and a nearby one of 0.00106 (limit 0.001). I use 6 newer TESS sectors (11 to 35 transits, signal-to-noise ratio 1.9 to 19.5), pixel images excluding 9 neighbours, and Gaia companion limits.
- TOI-1056.01, [Machine-learned rankings of open TESS candidates](https://zenodo.org/records/25532749), [ExoMiner++ 2.0](https://zenodo.org/records/18355195): the score for a planet is low or unsure.
- TOI-1056.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): the dip is too weak in the slow images to say which star it comes from.
- TOI-1056.01, [Guerrero et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021ApJS..254...39G): the centre of the light may move a little.
- TOI-1056.01, [Osborn et al. (2020)](https://ui.adsabs.harvard.edu/abs/2020A%26A...633A..53O): the neural network gives a low score for a planet.
- TOI-1056.01, [Collier and Derfer (2026)](https://auto-fpp.com/): the odds of a false alarm came out above the limit.
- TOI-1056.01, [The TESS mission's own search](https://archive.stsci.edu/tess/bulk_downloads/bulk_downloads_tce.html): the centre of the light seemed to move away from the star.
- What I measure for TOI-1056.01: false-positive probability 0.2 percent, nearby false-positive probability 0 percent, on-target probability 0.9999, signal-to-noise 19.5 sigma (`fpp_01.json`). All rules hold, also those for the source of the light, the strength of the signal and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-1056_TIC-421894914.json](TOI-1056_TIC-421894914.json).
- Public light-curve file list: [TOI-1056_TIC-421894914_light-curve-files.csv](TOI-1056_TIC-421894914_light-curve-files.csv).
- Folded light and transit tables: [TOI-1056.01_transit_folded_light.csv](TOI-1056.01_transit_folded_light.csv) (the numbers of the picture), [TOI-1056.01_folded-light.csv](TOI-1056.01_folded-light.csv), [TOI-1056.01_transits.csv](TOI-1056.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-1056, TIC 421894914, Gaia DR3 and DR4 6357011163877476096, 2MASS J22370201-7655030, WISE J223702.07-765503.2.
- Alternate spellings: TOI1056, TIC-421894914, TIC421894914.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
