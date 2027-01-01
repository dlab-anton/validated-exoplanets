# EPIC 220666631.01: a statistically validated planet, 3.3 Earth radii, 15.9842 days (TIC 369476611)

EPIC 220666631.01 is a statistically validated planet around EPIC 220666631 (TIC 369476611), 658 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 220666631.01 | 15.98423 | 3.35 | 0.42 % | 0.24 % | 0.28 % | validated |

![Folded light and single transits of EPIC 220666631.01, period 15.98423 days](EPIC-220666631.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 220666631.01 was first listed by Kruse and co-authors on 2019-07-25 (UTC), at twice this period; newly validated here. ogienet/marion-survey (2026) detected the signal too.
  Kruse et al. 2019 give EPIC 220666631.01 twice my period: 31.9761 days, with a transit at barycentric Julian date (BJD) 2457405.73. Halfway between their transits I see 2 more dips, measured alone, with the depth in parts per million (ppm): BJD 2457421.70 (456 ± 101 ppm), BJD 2457453.69 (509 ± 87 ppm). Odd and even transits are equally deep (1.7 sigma apart) and fit one period (1.1 sigma). So I take 15.98423 days.

A search of 52 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- K2 recorded 4 usable dips 15.9842 days apart. TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.28 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- EPIC 220666631.01, [frantorres14/exoplanets-classification-nasa-space-apps-challenge](<https://github.com/frantorres14/exoplanets-classification-nasa-space-apps-challenge/blob/0da6193501efa4e921451cf6da01f79d897ca1ac/reports/k2/neural_network/candidate_predictions.csv>) (2 findings, one shown): prediction `FALSE POSITIVE`. ([source](record/finding_sources.json))
- What I measure for EPIC 220666631.01: chance of another cause 0.2755%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))

EPIC 220666631.01 — 2 more findings (2 works) could count against it: the chance of another cause. My own measurements answer each one. 3 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-220666631_TIC-369476611.json](EPIC-220666631_TIC-369476611.json).
- Public light-curve file list: [EPIC-220666631_TIC-369476611_light-curve-files.csv](EPIC-220666631_TIC-369476611_light-curve-files.csv).
- Folded light and transit tables: [EPIC-220666631.01_transit_folded_light.csv](EPIC-220666631.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-220666631.01_folded-light.csv](EPIC-220666631.01_folded-light.csv), [EPIC-220666631.01_transits.csv](EPIC-220666631.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 220666631, TIC 369476611, Gaia DR3 and DR4 2581680691025146496, 2MASS J01020549+1035328, WISE J010205.49+103532.9.
- Alternate spellings: EPIC-220666631, EPIC220666631, TIC-369476611, TIC369476611.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
