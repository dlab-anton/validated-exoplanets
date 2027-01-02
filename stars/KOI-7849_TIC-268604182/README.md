# KOI-7849.01: a statistically validated planet, 1.5 Earth radii, 5.0263 days (TIC 268604182)

KOI-7849.01 is a statistically validated planet around KOI-7849 (KIC 7778664, TIC 268604182), 1557 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), Kepler and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| KOI-7849.01 | 5.02626 | 1.48 | 2.4 % | 1.52 % | 1.4 % | validated |

![Folded light and single transits of KOI-7849.01, period 5.02626 days](KOI-7849.01_transit.svg)

## Who found it

- In the lists I searched, KOI-7849.01 was first listed by the Kepler project (reported in 2020); newly validated here.

A search of 52 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Kepler recorded 241 usable dips for KOI-7849.01 (period 5.02626 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in Kepler light, 2 of 1343 recovered periods were wrong.
- Telescope pixel images rule out 104 of 127 nearby stars as the source of the dip. The false-positive probability counts the others.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1.4 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.4 %); Gaia's limits on unseen companions bring it down.
- KOI-7849.01 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.
- Burke et al. (2019) built their Kepler noise sample on quiet G- and K-type dwarf stars (3900 to 6000 kelvin, log g above 3.8). This star is hotter (6042 kelvin), so that sample does not cover it directly.

## What others doubted, and what I found

- Valizadegan et al. (July 2023, Kepler quarters 1 to 17) gave KOI-7849.01 an ExoMiner score of 0.00427 (below the 0.5 limit), using the same Kepler light.

A classifier score is not a false-positive probability, and Kepler final vetting lists it as a candidate (score 0.921). This signal lies outside the Kepler instrumental-noise region (period 5.03 days, at most 12 days). My test on false positives with such scores is still open.

- KOI-7849.01, [Sicoli (2026)](<https://zenodo.org/records/20557165>) (2 findings, one shown): classification `ambiguous`. Prediction `AMBIGUOUS — score=0.403`. ([source](record/finding_sources.json))
- What I measure for KOI-7849.01: chance of another cause 1.411%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))

KOI-7849.01 — 2 more findings (2 works) could count against it: the chance of another cause. My own measurements answer each one. 4 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic), Gemini (Google) and Codex (OpenAI) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/4209a4bd0966/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [KOI-7849_TIC-268604182.json](KOI-7849_TIC-268604182.json).
- Public light-curve file list: [KOI-7849_TIC-268604182_light-curve-files.csv](KOI-7849_TIC-268604182_light-curve-files.csv).
- Folded light and transit tables: [KOI-7849.01_transit_folded_light.csv](KOI-7849.01_transit_folded_light.csv) (the numbers of the picture), [KOI-7849.01_folded-light.csv](KOI-7849.01_folded-light.csv), [KOI-7849.01_transits.csv](KOI-7849.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/4209a4bd0966/src/astronomy/again.py) (`python3 ../../programs/4209a4bd0966/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/4209a4bd0966/src/astronomy/twice.py --odds .` (or [twice](../../programs/4209a4bd0966/tools/twice)).
- Star identifiers: KOI-7849, KIC 7778664, TIC 268604182, Gaia DR3 and DR4 2075972137594356224, 2MASS J19563519+4327354.
- Alternate spellings: KOI7849, KIC-7778664, KIC7778664, TIC-268604182, TIC268604182.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, Kepler and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-02: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
