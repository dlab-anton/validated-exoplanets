# TIC 288953213.01: a statistically validated planet, 2.8 Earth radii, 2.2325 days

TIC 288953213.01 is a statistically validated planet around TIC 288953213, 233 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 288953213.01 | 2.23251 | 2.82 | 1.2 % | 0.42 % | 0.21 % | validated |

![Folded light and single transits of TIC 288953213.01, period 2.23251 days](TIC-288953213.01_transit.svg)

## Who found it

- TIC 288953213.01 was reported earlier by the Exoplanet Follow-up Observing Program (ExoFOP) user montalto (2022).

A search of 47 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28.

## Why it passes as a planet

- Public TESS light curves show 51 repeating dips of TIC 288953213.01 every 2.23251 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.21 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- The star may have a companion. With that case weighed in, the false-positive probability is 1.2 percent. This number is held against the limit of 1.5 percent.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- Gaia's summary says that the star's velocity varies (the test of Katz et al. 2023). None of its 68 single speeds makes that alone. Of 264 field stars of Gaia with lines of 37 km/s and a goodness near 6.3, about 48 per cent are pairs. So the star may have a companion, and the odds have to hold with a companion taken for certain (see "the star shows no sign of a companion" in [RULES.md](RULES.md)). For signal .01 the chance of another cause is then 0.023. With both cases, each weighted by its chance, it is 0.012, and the limit is 0.015. This weighting is my own step.

## What others doubted, and what I found


TIC 288953213.01 — 1 more finding (1 work) could count against it: the chance of another cause. My own measurements answer it. Chance of another cause 0.2104%, below my limit of 1.5%. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/eef725225b04/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-288953213.json](TIC-288953213.json).
- Public light-curve file list: [TIC-288953213_light-curve-files.csv](TIC-288953213_light-curve-files.csv).
- Folded light and transit tables: [TIC-288953213.01_folded-light.csv](TIC-288953213.01_folded-light.csv), [TIC-288953213.01_transits.csv](TIC-288953213.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/eef725225b04/src/astronomy/again.py) (`python3 ../../programs/eef725225b04/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/eef725225b04/src/astronomy/twice.py --odds .` (or [twice](../../programs/eef725225b04/tools/twice)).
- Star identifiers: TIC 288953213, Gaia DR3 and DR4 485210225028447616, 2MASS J05472251+7001083, WISE J054722.49+700107.9, TYC 4348-01003-1.
- Alternate spellings: TIC-288953213, TIC288953213.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: clarified the record and sources. Earlier versions remain in the repository log.
