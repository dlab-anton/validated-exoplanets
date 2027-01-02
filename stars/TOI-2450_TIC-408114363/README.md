# TOI-2450.01: a statistically validated planet, 6.9 Earth radii, 17.8852 days (TIC 408114363)

TOI-2450.01 is a statistically validated planet around TOI-2450 (TIC 408114363), 189 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-2450.01 | 17.88524 | 6.90 | 2.5 % | 0.83 % | 0.37 % | validated |

![Folded light and single transits of TOI-2450.01, period 17.88524 days](TOI-2450.01_transit.svg)

## Who found it

- In the lists I searched, TOI-2450.01 was first listed by the TESS project on 2021-02-03 (UTC); newly validated here. Also listed by Martinho and Valizadegan in Zenodo record 17707413, 2025-12-10 (UTC). The TESS mission's own signal search detected the signal too.

A search of 48 public lists and archives on 2026-12-31 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, NASA Technical Reports Server, DataCite, Europe PMC, Semantic Scholar and Gemini did not answer on 2026-12-31.

## Why it passes as a planet

- Public TESS light curves show 5 repeating dips of TOI-2450.01 every 17.88524 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.37 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.5 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-2450.01, [The Bayesian Exoplanets catalogue](<https://bayesianexoplanets.github.io>): chance of another cause 0.01652, above my limit of 0.015. ([source](record/finding_sources.json))
- What I measure for TOI-2450.01: chance of another cause 0.3724%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))

TOI-2450.01 — 7 more findings (3 works) could count against it: the chance of another cause and a companion. My own measurements answer each one. Gaia motion error for one star 0.989, below my limit of 1.4. No individual speeds in the record. 2 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic), Gemini (Google) and Codex (OpenAI) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/4209a4bd0966/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-2450_TIC-408114363.json](TOI-2450_TIC-408114363.json).
- Public light-curve file list: [TOI-2450_TIC-408114363_light-curve-files.csv](TOI-2450_TIC-408114363_light-curve-files.csv).
- Folded light and transit tables: [TOI-2450.01_transit_folded_light.csv](TOI-2450.01_transit_folded_light.csv) (the numbers of the picture), [TOI-2450.01_folded-light.csv](TOI-2450.01_folded-light.csv), [TOI-2450.01_transits.csv](TOI-2450.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/4209a4bd0966/src/astronomy/again.py) (`python3 ../../programs/4209a4bd0966/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/4209a4bd0966/src/astronomy/twice.py --odds .` (or [twice](../../programs/4209a4bd0966/tools/twice)).
- Star identifiers: TOI-2450, TIC 408114363, Gaia DR3 and DR4 3241613136295387136, 2MASS J05114856+0647445, WISE J051148.59+064744.6.
- Alternate spellings: TOI2450, TIC-408114363, TIC408114363.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-02: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
