# TIC 67707363.01: a statistically validated planet, 6.7 Earth radii, 9.7110 days

TIC 67707363.01 is a statistically validated planet around TIC 67707363, 402 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 67707363.01 | 9.71095 | 6.68 | 2.1 % | 0.92 % | 0.64 % | validated |

![Folded light and single transits of TIC 67707363.01, period 9.71095 days](TIC-67707363.01_transit.svg)

## Who found it

- In the lists I searched, TIC 67707363.01 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user montalto on 2022-10-20.

A search of 47 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28. AI readers also checked 2 earlier works for this signal and found no prior validation.

## Why it passes as a planet

- Public TESS light curves show 6 repeating dips of TIC 67707363.01 every 9.71095 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.64 percent. All 22 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.1 %); Gaia's limits on unseen companions bring it down.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-67707363.json](TIC-67707363.json).
- Public light-curve file list: [TIC-67707363_light-curve-files.csv](TIC-67707363_light-curve-files.csv).
- Folded light and transit tables: [TIC-67707363.01_transit_folded_light.csv](TIC-67707363.01_transit_folded_light.csv) (the numbers of the picture), [TIC-67707363.01_folded-light.csv](TIC-67707363.01_folded-light.csv), [TIC-67707363.01_transits.csv](TIC-67707363.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 67707363, Gaia DR3 and DR4 1289776106305501184, 2MASS J15003557+3329153, WISE J150035.60+332914.8, TYC 2565-00466-1.
- Alternate spellings: TIC-67707363, TIC67707363.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
