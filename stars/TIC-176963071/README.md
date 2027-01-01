# TIC 176963071.01: a statistically validated planet, 2.7 Earth radii, 5.4595 days

TIC 176963071.01 is a statistically validated planet around TIC 176963071, 68 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 176963071.01 | 5.45948 | 2.71 | 1.3 % | 0.2 % | 0.17 % | validated |

![Folded light and single transits of TIC 176963071.01, period 5.45948 days](TIC-176963071.01_transit.svg)

## Who found it

- In the lists I searched, TIC 176963071.01 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user knguyen on 2022-10-19.

A search of 50 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, ESO, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28. AI readers also checked 6 earlier works for this signal, notably [github:eumemic/exoplanets](https://github.com/eumemic/exoplanets/tree/e2eee928fd62), and found no prior validation.

## Why it passes as a planet

- Public TESS light curves show 6 repeating dips of TIC 176963071.01 every 5.45948 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.17 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-176963071.json](TIC-176963071.json).
- Public light-curve file list: [TIC-176963071_light-curve-files.csv](TIC-176963071_light-curve-files.csv).
- Folded light and transit tables: [TIC-176963071.01_transit_folded_light.csv](TIC-176963071.01_transit_folded_light.csv) (the numbers of the picture), [TIC-176963071.01_folded-light.csv](TIC-176963071.01_folded-light.csv), [TIC-176963071.01_transits.csv](TIC-176963071.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 176963071, Gaia DR3 and DR4 3659074164939708544, 2MASS J13534190-0045586, WISE J135341.79-004559.6, APASS 1541938.
- Alternate spellings: TIC-176963071, TIC176963071.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
