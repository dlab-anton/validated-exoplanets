# KOI-4856.01: a statistically validated planet, 2.8 Earth radii, 147.3878 days (TIC 272495993)

KOI-4856.01 is a statistically validated planet around KOI-4856 (KIC 9782748, TIC 272495993), 1404 parsecs away, tested with public data from Kepler and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| KOI-4856.01 | 147.38781 | 2.80 | 1.8 % | 1.2 % | 1 % | validated |

![Folded light and single transits of KOI-4856.01, period 147.38781 days](KOI-4856.01_transit.svg)

## Who found it

- In the lists I searched, KOI-4856.01 was first listed by the Kepler project (reported in 2014). Thompson et al. 2015 and Coughlin et al. 2016 detected the signal too.

A search of 52 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public Kepler light curves show 7 repeating dips of KOI-4856.01 every 147.38781 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in Kepler light, 2 of 1343 recovered periods were wrong.
- Telescope pixel images rule out 62 of 65 nearby stars as the source of the dip. The false-positive probability counts the others.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1 percent. All 25 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (1.8 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found


KOI-4856.01 — 5 more findings (3 works) could count against it: the chance of another cause. My own measurements answer each one. Chance of another cause 1.04%, below my limit of 1.5%. 2 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [KOI-4856_TIC-272495993.json](KOI-4856_TIC-272495993.json).
- Public light-curve file list: [KOI-4856_TIC-272495993_light-curve-files.csv](KOI-4856_TIC-272495993_light-curve-files.csv).
- Folded light and transit tables: [KOI-4856.01_transit_folded_light.csv](KOI-4856.01_transit_folded_light.csv) (the numbers of the picture), [KOI-4856.01_folded-light.csv](KOI-4856.01_folded-light.csv), [KOI-4856.01_transits.csv](KOI-4856.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: KOI-4856, KIC 9782748, TIC 272495993, Gaia DR3 and DR4 2080333797136551040, 2MASS J19460514+4632259.
- Alternate spellings: KOI4856, KIC-9782748, KIC9782748, TIC-272495993, TIC272495993.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from Kepler and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
