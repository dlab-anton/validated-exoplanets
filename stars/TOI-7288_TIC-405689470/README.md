# TOI-7288.01: a statistically validated planet, 3.0 Earth radii, 7.9871 days (TIC 405689470)

> Updated on 2026-12-30: added earlier doubt notes and measurements for TOI-7288.01.

TOI-7288.01 is a statistically validated planet around TOI-7288 (KIC 12299087, TIC 405689470), 131 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-7288.01 | 7.98710 | 2.99 | 5.8 % | 0.38 % | 0.2 % | validated |

![Folded light and single transits of TOI-7288.01, period 7.98710 days](TOI-7288.01_transit.svg)

## Who found it

- In the lists I searched, TOI-7288.01 was first listed by TESS project on 2025-03-06.

A search of 51 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28.

## Why it passes as a planet

- Public TESS light curves show 36 repeating dips of TOI-7288.01 every 7.98710 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.2 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Without the pixel-image check, false-positive probabilities rise to 48 percent, so TOI-7288.01 would not pass validation.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (5.8 % and 4.6 % for a neighbouring star); pixel images that exclude neighbouring stars bring it down.

## What others doubted, and what I found

- TOI-7288.01, [Lafarga et al. (2026)](https://zenodo.org/records/19661443): a chance of about a quarter that the light is lost on a nearby star.
- TOI-7288.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): the dip is too weak in the slow images to say which star it comes from.
- TOI-7288.01, [ad_astra](https://github.com/mariyaholic/ad_astra): an automated check came to no result or did not find the signal again.
- What I measure for TOI-7288.01: false-positive probability 0.2 percent, nearby false-positive probability 0 percent, on-target probability 0.9994, signal-to-noise 15.6 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the strength of the signal.
- For TOI-7288.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io) noted: from the folded light alone, other causes came out above the limit. I measure false-positive probability 0.2 percent and nearby false-positive probability 0 percent, with pixel images and Gaia data added.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-7288_TIC-405689470.json](TOI-7288_TIC-405689470.json).
- Public light-curve file list: [TOI-7288_TIC-405689470_light-curve-files.csv](TOI-7288_TIC-405689470_light-curve-files.csv).
- Folded light and transit tables: [TOI-7288.01_transit_folded_light.csv](TOI-7288.01_transit_folded_light.csv) (the numbers of the picture), [TOI-7288.01_folded-light.csv](TOI-7288.01_folded-light.csv), [TOI-7288.01_transits.csv](TOI-7288.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-7288, KIC 12299087, TIC 405689470, Gaia DR3 and DR4 2133796244361243136, 2MASS J19041885+5101226.
- Alternate spellings: TOI7288, KIC-12299087, KIC12299087, TIC-405689470, TIC405689470.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
