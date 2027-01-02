# EPIC 247562358.01: a statistically validated planet, 2.4 Earth radii, 3.0920 days (TIC 18483759)

EPIC 247562358.01 is a statistically validated planet around EPIC 247562358 (TIC 18483759), 301 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 247562358.01 | 3.09204 | 2.35 | 4.5 % | 2 % | 1.1 % | validated |

![Folded light and single transits of EPIC 247562358.01, period 3.09204 days](EPIC-247562358.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 247562358.01 was first listed by Dattilo and co-authors on 2019-03-25 (UTC); newly validated here. Also listed by Zink et al. 2021, 2021-09-06 (UTC); Berger et al. 2026.

A search of 51 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- K2 recorded 23 usable dips for EPIC 247562358.01 (period 3.09204 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1.1 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (4.5 %); Gaia's limits on unseen companions bring it down.
- EPIC 247562358.01 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- EPIC 247562358.01, [frantorres14/exoplanets-classification-nasa-space-apps-challenge](<https://github.com/frantorres14/exoplanets-classification-nasa-space-apps-challenge/blob/0da6193501efa4e921451cf6da01f79d897ca1ac/reports/k2/neural_network/candidate_predictions.csv>): prediction `FALSE POSITIVE`. ([source](record/finding_sources.json))
- What I measure for EPIC 247562358.01: chance of another cause 1.13%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))

EPIC 247562358.01 — I found 3 other entries. None raises a further objection. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic), Gemini (Google) and Codex (OpenAI) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ce31ddf8fef5/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-247562358_TIC-18483759.json](EPIC-247562358_TIC-18483759.json).
- Public light-curve file list: [EPIC-247562358_TIC-18483759_light-curve-files.csv](EPIC-247562358_TIC-18483759_light-curve-files.csv).
- Folded light and transit tables: [EPIC-247562358.01_transit_folded_light.csv](EPIC-247562358.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-247562358.01_folded-light.csv](EPIC-247562358.01_folded-light.csv), [EPIC-247562358.01_transits.csv](EPIC-247562358.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ce31ddf8fef5/src/astronomy/again.py) (`python3 ../../programs/ce31ddf8fef5/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ce31ddf8fef5/src/astronomy/twice.py --odds .` (or [twice](../../programs/ce31ddf8fef5/tools/twice)).
- Star identifiers: EPIC 247562358, TIC 18483759, Gaia DR3 and DR4 3413106954176229760, 2MASS J04464428+2240271, WISE J044644.27+224026.7.
- Alternate spellings: EPIC-247562358, EPIC247562358, TIC-18483759, TIC18483759.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-02: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
