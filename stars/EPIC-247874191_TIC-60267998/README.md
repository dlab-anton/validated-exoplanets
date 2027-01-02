# EPIC 247874191.01: a statistically validated planet, 3.0 Earth radii, 7.6210 days (TIC 60267998)

EPIC 247874191.01 is a statistically validated planet around EPIC 247874191 (TIC 60267998), 863 parsecs away, tested with public data from K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 247874191.01 | 7.62104 | 3.03 | 1.1 % | 0.6 % | 0.46 % | validated |

![Folded light and single transits of EPIC 247874191.01, period 7.62104 days](EPIC-247874191.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 247874191.01 was first listed by del Ser and co-authors in 2023; newly validated here.

A search of 52 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public K2 light curves show 10 repeating dips of EPIC 247874191.01 every 7.62104 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.46 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- EPIC 247874191.01, [frantorres14/exoplanets-classification-nasa-space-apps-challenge](<https://github.com/frantorres14/exoplanets-classification-nasa-space-apps-challenge/blob/0da6193501efa4e921451cf6da01f79d897ca1ac/reports/k2/xgboost/candidate_predictions.csv>) (2 findings, one shown): prediction `FALSE POSITIVE`. ([source](record/finding_sources.json))
- What I measure for EPIC 247874191.01: chance of another cause 0.4626%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))

EPIC 247874191.01 — 2 more findings (1 work) could count against it: the chance of another cause. My own measurements answer each one. 5 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic), Gemini (Google) and Codex (OpenAI) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ce31ddf8fef5/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-247874191_TIC-60267998.json](EPIC-247874191_TIC-60267998.json).
- Public light-curve file list: [EPIC-247874191_TIC-60267998_light-curve-files.csv](EPIC-247874191_TIC-60267998_light-curve-files.csv).
- Folded light and transit tables: [EPIC-247874191.01_transit_folded_light.csv](EPIC-247874191.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-247874191.01_folded-light.csv](EPIC-247874191.01_folded-light.csv), [EPIC-247874191.01_transits.csv](EPIC-247874191.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ce31ddf8fef5/src/astronomy/again.py) (`python3 ../../programs/ce31ddf8fef5/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ce31ddf8fef5/src/astronomy/twice.py --odds .` (or [twice](../../programs/ce31ddf8fef5/tools/twice)).
- Star identifiers: EPIC 247874191, TIC 60267998, Gaia DR3 and DR4 153133180584925952, 2MASS J04530549+2455000, WISE J045305.49+245500.1.
- Alternate spellings: EPIC-247874191, EPIC247874191, TIC-60267998, TIC60267998.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-02: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
