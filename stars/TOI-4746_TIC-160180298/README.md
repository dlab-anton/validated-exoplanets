# TOI-4746.01: a statistically validated planet, 4.3 Earth radii, 7.5397 days (TIC 160180298)

> Updated on 2026-12-30: added earlier doubt notes and measurements for TOI-4746.01.

TOI-4746.01 is a statistically validated planet around TOI-4746 (TIC 160180298), 219 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-4746.01 | 7.53967 | 4.30 | 0.89 % | 0.31 % | 0.15 % | validated |

![Folded light and single transits of TOI-4746.01, period 7.53967 days](TOI-4746.01_transit.svg)

## Who found it

- In the lists I searched, TOI-4746.01 was first listed by TESS project on 2021-12-21.

A search of 50 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 17 repeating dips of TOI-4746.01 every 7.53967 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.15 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- TOI-4746.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): a neighbouring star is close enough to be the source of the dip.
- TOI-4746.01, [Hunt v2](https://zenodo.org/records/24571362): a neighbour 19 arcseconds away is bright enough to make the dip.
- What I measure for TOI-4746.01: false-positive probability 0.15 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 30.7 sigma (`fpp_01.json`). All rules hold, also those for the source of the light.
- For TOI-4746.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io) noted: from the folded light alone, other causes came out above the limit. I measure false-positive probability 0.15 percent and nearby false-positive probability 0 percent, with pixel images and Gaia data added.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-4746_TIC-160180298.json](TOI-4746_TIC-160180298.json).
- Public light-curve file list: [TOI-4746_TIC-160180298_light-curve-files.csv](TOI-4746_TIC-160180298_light-curve-files.csv).
- Folded light and transit tables: [TOI-4746.01_transit_folded_light.csv](TOI-4746.01_transit_folded_light.csv) (the numbers of the picture), [TOI-4746.01_folded-light.csv](TOI-4746.01_folded-light.csv), [TOI-4746.01_transits.csv](TOI-4746.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-4746, TIC 160180298, Gaia DR3 and DR4 4806853421166504320, 2MASS J05163106-4126514, WISE J051631.10-412650.9.
- Alternate spellings: TOI4746, TIC-160180298, TIC160180298.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
