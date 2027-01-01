# EPIC 211736305.01: a statistically validated planet, 2.2 Earth radii, 14.5564 days (TIC 21288020)

EPIC 211736305.01 is a statistically validated planet around EPIC 211736305 (TIC 21288020), 538 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 211736305.01 | 14.55643 | 2.24 | 4.3 % | 2 % | 1.47 % | validated |

![Folded light and single transits of EPIC 211736305.01, period 14.55643 days](EPIC-211736305.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 211736305.01 was first listed by Dattilo and co-authors on 2019-03-25 (UTC); newly validated here. Also listed by Kruse et al. 2019, 2019-07-25 (UTC).

A search of 52 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- K2 recorded 13 usable dips for EPIC 211736305.01 (period 14.55643 days). TESS could not show their recurrence. I left out 6 K2 measurements because extra light across the whole image added more brightness inside the star's patch than one dip can bear.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1.47 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (4.3 %); Gaia's limits on unseen companions bring it down.
- EPIC 211736305.01 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- EPIC 211736305.01, [frantorres14/exoplanets-classification-nasa-space-apps-challenge](<https://github.com/frantorres14/exoplanets-classification-nasa-space-apps-challenge/blob/0da6193501efa4e921451cf6da01f79d897ca1ac/reports/k2/random_forest/candidate_predictions.csv>) (2 findings, one shown): prediction `FALSE POSITIVE`. ([source](record/finding_sources.json))
- What I measure for EPIC 211736305.01: chance of another cause 1.474%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))

EPIC 211736305.01 — I found 4 other entries. None raises a further objection. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-211736305_TIC-21288020.json](EPIC-211736305_TIC-21288020.json).
- Public light-curve file list: [EPIC-211736305_TIC-21288020_light-curve-files.csv](EPIC-211736305_TIC-21288020_light-curve-files.csv).
- Folded light and transit tables: [EPIC-211736305.01_transit_folded_light.csv](EPIC-211736305.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-211736305.01_folded-light.csv](EPIC-211736305.01_folded-light.csv), [EPIC-211736305.01_transits.csv](EPIC-211736305.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 211736305, TIC 21288020, Gaia DR3 and DR4 657999233245712640, 2MASS J08393780+1624509, WISE J083937.78+162450.7.
- Alternate spellings: EPIC-211736305, EPIC211736305, TIC-21288020, TIC21288020.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
