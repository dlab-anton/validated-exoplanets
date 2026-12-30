# KOI-7764.01: a statistically validated planet, 2.4 Earth radii, 227.8020 days (TIC 137408113)

KOI-7764.01 is a statistically validated planet around KOI-7764 (KIC 6124137, TIC 137408113), 1361 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), Kepler and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| KOI-7764.01 | 227.80202 | 2.38 | 0.48 % | 0.36 % | 0.29 % | validated |

![Folded light and single transits of KOI-7764.01, period 227.80202 days](KOI-7764.01_transit.svg)

## Who found it

- KOI-7764.01 was first listed by Kepler project.

A search of 53 public lists and archives on 2026-12-30 found no earlier validation. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS and Kepler light curves show 6 repeating dips of KOI-7764.01 every 227.80202 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in Kepler light, 2 of 1343 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.29 percent. All 24 validation rules pass ([RULES.md](RULES.md)).

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- KOI-7764.01, [ExoVet-AgentBench](https://zenodo.org/records/24713575): their fixed-rule classifier rates it 0.449 and labels it a non-candidate.
- KOI-7764.01, [A synthetic classifier of Kepler candidates](https://zenodo.org/records/20557165), [Virtual Lab: Eksoplanet](https://zenodo.org/records/25200670), [ExoMiner++ 2.0](https://zenodo.org/records/18355195): the score for a planet is low or unsure.
- KOI-7764.01, [A calibrated regression on Kepler candidates](https://zenodo.org/records/25624622): the score for a planet lies in its uncertain range.
- KOI-7764.01, [macrogrants/skydex](https://github.com/macrogrants/skydex): a fainter neighbouring star lies 3.4 arcseconds away.
- KOI-7764.01, [Valizadegan et al. (2023)](https://ui.adsabs.harvard.edu/abs/2023AJ....166...28V): their classifier gives low planet scores, down to 0.257.
- What I measure for KOI-7764.01: false-positive probability 0.29 percent, nearby false-positive probability 0.00021 percent, on-target probability 0.9997, signal-to-noise 8.2 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/b7498a1f40d5/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [KOI-7764_TIC-137408113.json](KOI-7764_TIC-137408113.json).
- Public light-curve file list: [KOI-7764_TIC-137408113_light-curve-files.csv](KOI-7764_TIC-137408113_light-curve-files.csv).
- Folded light and transit tables: [KOI-7764.01_folded-light.csv](KOI-7764.01_folded-light.csv), [KOI-7764.01_transits.csv](KOI-7764.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/b7498a1f40d5/src/astronomy/again.py) (`python3 ../../programs/b7498a1f40d5/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/b7498a1f40d5/src/astronomy/twice.py --odds .` (or [twice](../../programs/b7498a1f40d5/tools/twice)).
- Star identifiers: KOI-7764, KIC 6124137, TIC 137408113, Gaia DR3 and DR4 2101648482874276608, 2MASS J19280251+4128015.
- Alternate spellings: KOI7764, KIC-6124137, KIC6124137, TIC-137408113, TIC137408113.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, Kepler and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2026-12-30: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
