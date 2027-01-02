# TOI-6372.01: a statistically validated planet, 2.7 Earth radii, 6.5587 days (TIC 115899725)

TOI-6372.01 is a statistically validated planet around TOI-6372 (TIC 115899725), 93 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-6372.01 | 6.55871 | 2.70 | 1.4 % | 0.31 % | 0.18 % | validated |

![Folded light and single transits of TOI-6372.01, period 6.55871 days](TOI-6372.01_transit.svg)

## Who found it

- In the lists I searched, TOI-6372.01 was first listed by the TESS project on 2023-05-03 (UTC); newly validated here. Also listed by Martinho and Valizadegan in Zenodo record 17707413, 2025-12-10 (UTC).

A search of 49 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28.

## Why it passes as a planet

- Public TESS light curves show 21 repeating dips of TOI-6372.01 every 6.55871 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.18 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found


TOI-6372.01 — 4 more findings (3 works) could count against it: the chance of another cause and the strength of the signal. My own measurements answer each one. Chance of another cause 0.1812%, below my limit of 1.5%. Signal above the noise 18.8 sigma, above my limit of 7 sigma. 5 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic), Gemini (Google) and Codex (OpenAI) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/4209a4bd0966/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-6372_TIC-115899725.json](TOI-6372_TIC-115899725.json).
- Public light-curve file list: [TOI-6372_TIC-115899725_light-curve-files.csv](TOI-6372_TIC-115899725_light-curve-files.csv).
- Folded light and transit tables: [TOI-6372.01_transit_folded_light.csv](TOI-6372.01_transit_folded_light.csv) (the numbers of the picture), [TOI-6372.01_folded-light.csv](TOI-6372.01_folded-light.csv), [TOI-6372.01_transits.csv](TOI-6372.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/4209a4bd0966/src/astronomy/again.py) (`python3 ../../programs/4209a4bd0966/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/4209a4bd0966/src/astronomy/twice.py --odds .` (or [twice](../../programs/4209a4bd0966/tools/twice)).
- Star identifiers: TOI-6372, TIC 115899725, Gaia DR3 and DR4 3449735771012538624, 2MASS J05375540+3517433, WISE J053755.39+351741.6.
- Alternate spellings: TOI6372, TIC-115899725, TIC115899725.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-02: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
