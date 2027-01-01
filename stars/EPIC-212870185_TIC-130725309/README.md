# EPIC 212870185.01: a statistically validated planet, 3.8 Earth radii, 6.1163 days (TIC 130725309)

EPIC 212870185.01 is a statistically validated planet around EPIC 212870185 (TIC 130725309), 465 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 212870185.01 | 6.11625 | 3.83 | 3.9 % | 2.1 % | 1.3 % | validated |

![Folded light and single transits of EPIC 212870185.01, period 6.11625 days](EPIC-212870185.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 212870185.01 was first listed by Crossfield and co-authors on 2018-06-08 (UTC); newly validated here. Also listed by Zink et al. 2021, 2021-09-06 (UTC); Berger et al. 2026.

A search of 51 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- K2 recorded 10 usable dips 6.1163 days apart. TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1.3 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (3.9 %); Gaia's limits on unseen companions bring it down.
- EPIC 212870185.01 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- EPIC 212870185.01, [frantorres14/exoplanets-classification-nasa-space-apps-challenge](<https://github.com/frantorres14/exoplanets-classification-nasa-space-apps-challenge/blob/0da6193501efa4e921451cf6da01f79d897ca1ac/reports/k2/neural_network/candidate_predictions.csv>) (2 findings, one shown): prediction `FALSE POSITIVE`. ([source](record/finding_sources.json))
- What I measure for EPIC 212870185.01: chance of another cause 1.338%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))

EPIC 212870185.01 — I found 4 other entries. None raises a further objection. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-212870185_TIC-130725309.json](EPIC-212870185_TIC-130725309.json).
- Public light-curve file list: [EPIC-212870185_TIC-130725309_light-curve-files.csv](EPIC-212870185_TIC-130725309_light-curve-files.csv).
- Folded light and transit tables: [EPIC-212870185.01_transit_folded_light.csv](EPIC-212870185.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-212870185.01_folded-light.csv](EPIC-212870185.01_folded-light.csv), [EPIC-212870185.01_transits.csv](EPIC-212870185.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 212870185, TIC 130725309, Gaia DR3 and DR4 3637291911880547584, 2MASS J13341881-0309200, WISE J133418.80-030919.9.
- Alternate spellings: EPIC-212870185, EPIC212870185, TIC-130725309, TIC130725309.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
