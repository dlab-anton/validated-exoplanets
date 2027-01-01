# TIC 85142299.01: a statistically validated planet, 4.6 Earth radii, 4.6418 days

> Updated on 2026-12-31: corrected what other works say about the signal.

> Updated on 2026-12-31: corrected what a score of Lafarga et al. (2026) means; I had misread it.

> Updated on 2026-12-31: removed a remark that the scores of Lafarga et al. (2026) do not support.

TIC 85142299.01 is a statistically validated planet around TIC 85142299, 410 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 85142299.01 | 4.64179 | 4.65 | 5 % | 0.92 % | 0.54 % | validated |

![Folded light and single transits of TIC 85142299.01, period 4.64179 days](TIC-85142299.01_transit.svg)

## Who found it

- In the lists I searched, TIC 85142299.01 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user montalto on 2022-10-20.

A search of 47 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28.

## Why it passes as a planet

- Public TESS light curves show 15 repeating dips of TIC 85142299.01 every 4.64179 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images rule out 15 of 16 nearby stars as the source of the dip. The false-positive probability counts the other one.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.54 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (5 % and 3.2 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TIC 85142299.01, [Lafarga et al. (2026)](https://zenodo.org/records/19661443): they give it a score of 0.99 on a scale where 1 means a planet and 0 a false positive of the kind they did not simulate.
- TIC 85142299.01, [Lafarga et al. (2026)](https://zenodo.org/records/19661443): they leave a chance of 36 per cent that the light is lost on a nearby star.
- What I measure for TIC 85142299.01: false-positive probability 0.54 percent, nearby false-positive probability 0 percent, on-target probability 0.9130, signal-to-noise 12.6 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-85142299.json](TIC-85142299.json).
- Public light-curve file list: [TIC-85142299_light-curve-files.csv](TIC-85142299_light-curve-files.csv).
- Folded light and transit tables: [TIC-85142299.01_transit_folded_light.csv](TIC-85142299.01_transit_folded_light.csv) (the numbers of the picture), [TIC-85142299.01_folded-light.csv](TIC-85142299.01_folded-light.csv), [TIC-85142299.01_transits.csv](TIC-85142299.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 85142299, Gaia DR3 and DR4 1087097866621001216, 2MASS J07294416+6102346, WISE J072944.14+610234.6, APASS 59075781.
- Alternate spellings: TIC-85142299, TIC85142299.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
