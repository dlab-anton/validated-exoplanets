# EPIC 250045116.01: a statistically validated planet, 2.4 Earth radii, 35.9603 days (TIC 294647915)

EPIC 250045116.01 is a statistically validated planet around EPIC 250045116 (TIC 294647915), 283 parsecs away, tested with public data from K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 250045116.01 | 35.96033 | 2.39 | 2.6 % | 1.2 % | 0.77 % | validated |

![Folded light and single transits of EPIC 250045116.01, period 35.96033 days](EPIC-250045116.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 250045116.01 was first listed by Zink et al. 2021.

A search of 51 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public K2 light curves show 3 repeating dips of EPIC 250045116.01 every 35.96033 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.77 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.6 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- EPIC 250045116.01, [frantorres14/exoplanets-classification-nasa-space-apps-challenge](https://github.com/frantorres14/exoplanets-classification-nasa-space-apps-challenge): their neural network appears to give a 29.6 per cent chance of a false alarm.
- EPIC 250045116.01, [ogienet/marion-survey](https://github.com/ogienet/marion-survey): their search paired dips 71.8994 days apart, longer than the proposed period.
- What I measure for EPIC 250045116.01: false-positive probability 0.77 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 13.1 sigma (`fpp_01.json`). All rules hold, also those for the strength of the signal and the period.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-250045116_TIC-294647915.json](EPIC-250045116_TIC-294647915.json).
- Public light-curve file list: [EPIC-250045116_TIC-294647915_light-curve-files.csv](EPIC-250045116_TIC-294647915_light-curve-files.csv).
- Folded light and transit tables: [EPIC-250045116.01_transit_folded_light.csv](EPIC-250045116.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-250045116.01_folded-light.csv](EPIC-250045116.01_folded-light.csv), [EPIC-250045116.01_transits.csv](EPIC-250045116.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 250045116, TIC 294647915, Gaia DR3 and DR4 6259927723118720256, 2MASS J15240571-1456363, WISE J152405.67-145637.0.
- Alternate spellings: EPIC-250045116, EPIC250045116, TIC-294647915, TIC294647915.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
