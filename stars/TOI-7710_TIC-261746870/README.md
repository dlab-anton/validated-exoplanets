# TOI-7710.01: a statistically validated planet, 1.2 Earth radii, 3.8459 days (TIC 261746870)

> Updated on 2026-12-30: added earlier doubt notes and measurements for TOI-7710.01.

TOI-7710.01 is a statistically validated planet around TOI-7710 (TIC 261746870), 73 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-7710.01 | 3.84585 | 1.24 | 5.3 % | 1 % | 0.68 % | validated |

![Folded light and single transits of TOI-7710.01, period 3.84585 days](TOI-7710.01_transit.svg)

## Who found it

- In the lists I searched, TOI-7710.01 was first listed by TESS project on 2026-04-09.

A search of 40 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO and Gemini did not answer on 2026-12-28. AI readers also checked 13 earlier works for this signal, notably [zenodo:25446285](https://zenodo.org/records/25446286), [zenodo:25434932](https://zenodo.org/records/25446210), and found no prior validation.

## Why it passes as a planet

- Public TESS light curves show 56 repeating dips of TOI-7710.01 every 3.84585 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.68 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (5.3 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- For TOI-7710.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io) noted: from the folded light alone, other causes came out above the limit. I measure false-positive probability 0.68 percent and nearby false-positive probability 0 percent, with pixel images and Gaia data added.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-7710_TIC-261746870.json](TOI-7710_TIC-261746870.json).
- Public light-curve file list: [TOI-7710_TIC-261746870_light-curve-files.csv](TOI-7710_TIC-261746870_light-curve-files.csv).
- Folded light and transit tables: [TOI-7710.01_transit_folded_light.csv](TOI-7710.01_transit_folded_light.csv) (the numbers of the picture), [TOI-7710.01_folded-light.csv](TOI-7710.01_folded-light.csv), [TOI-7710.01_transits.csv](TOI-7710.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-7710, HIP 8119, TIC 261746870, Gaia DR3 and DR4 4630728155368146816, 2MASS J01442226-8034269.
- Alternate spellings: TOI7710, HIP-8119, HIP8119, TIC-261746870, TIC261746870.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
