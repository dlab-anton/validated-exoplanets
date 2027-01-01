# EPIC 212393193.01: a statistically validated planet, 3.0 Earth radii, 14.4551 days (TIC 189677517)

EPIC 212393193.01 is a statistically validated planet around EPIC 212393193 (TIC 189677517), 365 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 212393193.01 | 14.45512 | 2.95 | 2.1 % | 1.1 % | 0.55 % | validated |

![Folded light and single transits of EPIC 212393193.01, period 14.45512 days](EPIC-212393193.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 212393193.01 was first listed by Pope and co-authors on 2016-06-03 (UTC); newly validated here.

A search of 51 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- K2 recorded 5 usable dips for EPIC 212393193.01 (period 14.45512 days). TESS could not show their recurrence. I left out 3 K2 measurements because extra light across the whole image added more brightness inside the star's patch than one dip can bear.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.55 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.1 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- EPIC 212393193.01, [Planet candidates from K2 campaigns 5-8 (Petigura+, 2018)](<https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/AJ/155/21/table2>): `Type` = `Other` (“Flag indicating whether the target is a planet candidate (PC), eclipsing binary (EB), or is not included in our candidate list (Other)”). ([source](record/finding_sources.json)) ([definition](record/doubts.json))
- EPIC 212393193.01, [Petigura et al. (2018)](<https://ui.adsabs.harvard.edu/abs/2018AJ....155...21P>): `Type` = `Other` (“Flag indicating whether the target is a planet candidate (PC), eclipsing binary (EB), or is not included in our candidate list (Other)”). ([source](record/finding_sources.json)) ([definition](record/doubts.json))
- EPIC 212393193.01, [Planet candidates from K2 campaigns 5-8 and follow-up optical spectroscopy](<https://ui.adsabs.harvard.edu/abs/2018AJ....155...21P>): `Type` = `Other` (“Flag indicating whether the target is a planet candidate (PC), eclipsing binary (EB), or is not included in our candidate list (Other)”). ([source](record/finding_sources.json)) ([definition](record/doubts.json))
- What I measure for EPIC 212393193.01: Gaia motion error for one star 0.9751, below my limit of 1.4. No individual speeds in the record. Difference between odd and even dips 0.2965 sigma, below my limit of 5 sigma. Strongest second dip 4.349 sigma. ([source](record/finding_sources.json))

EPIC 212393193.01 — 3 more findings (2 works) could count against it: the shape of the dip and the strength of the signal. My own measurements answer each one. Signal above the noise 16.54 sigma, above my limit of 7 sigma. 2 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-212393193_TIC-189677517.json](EPIC-212393193_TIC-189677517.json).
- Public light-curve file list: [EPIC-212393193_TIC-189677517_light-curve-files.csv](EPIC-212393193_TIC-189677517_light-curve-files.csv).
- Folded light and transit tables: [EPIC-212393193.01_transit_folded_light.csv](EPIC-212393193.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-212393193.01_folded-light.csv](EPIC-212393193.01_folded-light.csv), [EPIC-212393193.01_transits.csv](EPIC-212393193.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 212393193, TIC 189677517, Gaia DR3 and DR4 6301049320557719552, 2MASS J14021128-1504100, WISE J140211.28-150410.1.
- Alternate spellings: EPIC-212393193, EPIC212393193, TIC-189677517, TIC189677517.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
