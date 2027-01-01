# TIC 148624719.01: a statistically validated planet, 3.6 Earth radii, 2.7635 days

TIC 148624719.01 is a statistically validated planet around TIC 148624719, 162 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 148624719.01 | 2.76351 | 3.57 | 0.89 % | 0.26 % | 0.14 % | validated |

![Folded light and single transits of TIC 148624719.01, period 2.76351 days](TIC-148624719.01_transit.svg)

## Who found it

- In the lists I searched, TIC 148624719.01 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user montalto on 2022-10-20.

A search of 48 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28. AI readers also checked 3 earlier works for this signal, notably [Lafarga et al. 2026 (zenodo:19661442)](https://zenodo.org/records/19661443), and found no prior validation.

## Why it passes as a planet

- Public TESS light curves show 24 repeating dips of TIC 148624719.01 every 2.76351 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images rule out 4 of 5 nearby stars as the source of the dip. The false-positive probability counts the other one.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.14 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-148624719.json](TIC-148624719.json).
- Public light-curve file list: [TIC-148624719_light-curve-files.csv](TIC-148624719_light-curve-files.csv).
- Folded light and transit tables: [TIC-148624719.01_transit_folded_light.csv](TIC-148624719.01_transit_folded_light.csv) (the numbers of the picture), [TIC-148624719.01_folded-light.csv](TIC-148624719.01_folded-light.csv), [TIC-148624719.01_transits.csv](TIC-148624719.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 148624719, Gaia DR3 1045870445481478656, Gaia DR3 and DR4 1045870514201616640, 2MASS J10180959+5812106, WISE J101809.66+581210.0.
- Alternate spellings: TIC-148624719, TIC148624719.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
