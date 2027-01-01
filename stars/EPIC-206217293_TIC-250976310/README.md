# EPIC 206217293.91: a statistically validated planet, 2.3 Earth radii, 9.8910 days (TIC 250976310)

EPIC 206217293.91 is a statistically validated planet around EPIC 206217293 (TIC 250976310), 782 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 206217293.91 | 9.89101 | 2.33 | 0.25 % | 0.15 % | 0.1003 % | validated |

![Folded light and single transits of EPIC 206217293.91, period 9.89101 days](EPIC-206217293.91_transit.svg)

## Who found it

- In the lists I searched, EPIC 206217293.91 was first listed by Zink and co-authors on 2021-09-06 (UTC); newly validated here.

A search of 51 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- K2 recorded 6 usable dips 9.8910 days apart. TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.1003 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- EPIC 206217293.91, [Gaia-Kepler-TESS host stellar properties catalog (Berger+, 2026)](<https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=J/AJ/171/23/table5>): `Disp` = `LPPC` (“Dispositions are designated as KP, CP, PC, APC, or LPPC for Known Planet, Confirmed Planet, Planetary Candidate, Ambiguous Planetary Candidate, or Long Period Planetary Candidate, respectively”). ([source](record/finding_sources.json)) ([definition](record/doubts.json))
- EPIC 206217293.91, [work](<https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=J/AJ/162/259/table1>) (2 findings, one shown): `VFlag` = `LPPC` (The planet candidate (PC) flag identifies an unconfirmed candidate and the low priority planet candidate (LPPC) flag designates a weak or more difficult to validate candidate). ([source](record/finding_sources.json)) ([definition](record/doubts.json))
- EPIC 206217293.91, [work](<https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=J/AJ/162/259/table1>): `VFlag` = `LPPC` (The planet candidate (PC) flag identifies an unconfirmed candidate and the low priority planet candidate (LPPC) flag designates a weak or more difficult to validate candidate). ([source](record/finding_sources.json)) ([definition](record/doubts.json))
- What I measure for EPIC 206217293.91: chance of another cause 0.1003%, below my limit of 1.5%. Chance of a nearby source 0.009217%, below my limit of 0.1%. ([source](record/finding_sources.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-206217293_TIC-250976310.json](EPIC-206217293_TIC-250976310.json).
- Public light-curve file list: [EPIC-206217293_TIC-250976310_light-curve-files.csv](EPIC-206217293_TIC-250976310_light-curve-files.csv).
- Folded light and transit tables: [EPIC-206217293.91_transit_folded_light.csv](EPIC-206217293.91_transit_folded_light.csv) (the numbers of the picture), [EPIC-206217293.91_folded-light.csv](EPIC-206217293.91_folded-light.csv), [EPIC-206217293.91_transits.csv](EPIC-206217293.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 206217293, TIC 250976310, Gaia DR3 and DR4 2609099414349812352, 2MASS J22331086-0929048, WISE J223310.86-092904.9.
- Alternate spellings: EPIC-206217293, EPIC206217293, TIC-250976310, TIC250976310.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
