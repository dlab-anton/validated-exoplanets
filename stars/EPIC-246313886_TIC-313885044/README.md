# EPIC 246313886.01: a statistically validated planet, 1.1 Earth radii, 1.8285 days (TIC 313885044)

EPIC 246313886.01 is a statistically validated planet around EPIC 246313886 (TIC 313885044), 156 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 246313886.01 | 1.82850 | 1.06 | 4.9 % | 1.8 % | 1 % | validated |

![Folded light and single transits of EPIC 246313886.01, period 1.82850 days](EPIC-246313886.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 246313886.01 was first listed by Dattilo and co-authors on 2019-03-25 (UTC); newly validated here. Also listed by Castro González et al. 2020.

A search of 51 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- K2 recorded 29 usable dips for EPIC 246313886.01 (period 1.82850 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (4.9 %); Gaia's limits on unseen companions bring it down.
- EPIC 246313886.01 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- EPIC 246313886.01, [frantorres14/exoplanets-classification-nasa-space-apps-challenge](<https://github.com/frantorres14/exoplanets-classification-nasa-space-apps-challenge/blob/0da6193501efa4e921451cf6da01f79d897ca1ac/reports/k2/xgboost/candidate_predictions.csv>): prediction `FALSE POSITIVE`. ([source](record/finding_sources.json))
- What I measure for EPIC 246313886.01: chance of another cause 1.008%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))

EPIC 246313886.01 — 1 more finding (1 work) could count against it: the chance of another cause. My own measurements answer it. 3 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic), Gemini (Google) and Codex (OpenAI) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/4209a4bd0966/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-246313886_TIC-313885044.json](EPIC-246313886_TIC-313885044.json).
- Public light-curve file list: [EPIC-246313886_TIC-313885044_light-curve-files.csv](EPIC-246313886_TIC-313885044_light-curve-files.csv).
- Folded light and transit tables: [EPIC-246313886.01_transit_folded_light.csv](EPIC-246313886.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-246313886.01_folded-light.csv](EPIC-246313886.01_folded-light.csv), [EPIC-246313886.01_transits.csv](EPIC-246313886.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/4209a4bd0966/src/astronomy/again.py) (`python3 ../../programs/4209a4bd0966/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/4209a4bd0966/src/astronomy/twice.py --odds .` (or [twice](../../programs/4209a4bd0966/tools/twice)).
- Star identifiers: EPIC 246313886, TIC 313885044, Gaia DR3 and DR4 2640380112138907136, 2MASS J23350793-0247042, WISE J233507.95-024704.1.
- Alternate spellings: EPIC-246313886, EPIC246313886, TIC-313885044, TIC313885044.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-02: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
