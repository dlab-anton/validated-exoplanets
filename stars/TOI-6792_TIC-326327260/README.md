# TOI-6792.01: a statistically validated planet, 6.9 Earth radii, 7.9606 days (TIC 326327260)

TOI-6792.01 is a statistically validated planet around TOI-6792 (TIC 326327260), 260 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-6792.01 | 7.96060 | 6.92 | 6.3 % | 2.7 % | 0.93 % | validated |

![Folded light and single transits of TOI-6792.01, period 7.96060 days](TOI-6792.01_transit.svg)

## Who found it

- In the lists I searched, TOI-6792.01 was first listed by TESS project on 2023-11-02.

A search of 52 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 13 repeating dips of TOI-6792.01 every 7.96060 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.93 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (6.3 %); Gaia's limits on unseen companions bring it down.
- TOI-6792.01 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- TOI-6792.01, [Lafarga et al. (2026)](https://zenodo.org/records/19661443): their score leaves a chance for two stars that eclipse each other.
- TOI-6792.01, [Hunt v2](https://zenodo.org/records/24571362): a neighbouring star is close enough to be the source of the dip.
- What I measure for TOI-6792.01: false-positive probability 0.93 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 38.7 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-6792_TIC-326327260.json](TOI-6792_TIC-326327260.json).
- Public light-curve file list: [TOI-6792_TIC-326327260_light-curve-files.csv](TOI-6792_TIC-326327260_light-curve-files.csv).
- Folded light and transit tables: [TOI-6792.01_transit_folded_light.csv](TOI-6792.01_transit_folded_light.csv) (the numbers of the picture), [TOI-6792.01_folded-light.csv](TOI-6792.01_folded-light.csv), [TOI-6792.01_transits.csv](TOI-6792.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-6792, TIC 326327260, Gaia DR3 and DR4 6796958992018859648, 2MASS J20332180-2926293, WISE J203321.79-292629.5.
- Alternate spellings: TOI6792, TIC-326327260, TIC326327260.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
