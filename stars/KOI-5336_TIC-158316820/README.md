# WITHDRAWN: KOI-5336.01: validation withdrawn, 2.8 Earth radii, 265.6969 days (TIC 158316820)

> **KOI-5336.01 was withdrawn on 2026-12-31.** My own check found that my rules lacked a test for instrumental noise in Kepler light (Burke et al. 2019). My earlier tests used planted planets, so they could not show how often noise imitates one. Here that chance is 18.7 percent (0.187), above my 1 percent limit. KOI-5336.01 returns to candidate status, though it may well be a real planet. Two Kepler planets fail this test, and no other public planet changes: 712 validated planets become 710. The earlier record stays below and nothing was deleted.

> Updated on 2026-12-31: named refereed odds from published vetting tables.

I have withdrawn the earlier statistical validation for KOI-5336 (KIC 6934045, TIC 158316820), 1121 parsecs away, from the Transiting Exoplanet Survey Satellite (TESS) and Kepler; this page keeps the record.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| KOI-5336.01 | 265.69688 | 2.83 | 0.43 % | 0.24 % | 0.23 % | withdrawn |

- KOI-5336.01: first published on 2026-12-21, [10.5281/zenodo.25510059](https://doi.org/10.5281/zenodo.25510059); measured again with the current program. Period 265.70138 days then, 265.69688 days now; radius 2.88 Earth radii then, 2.83 Earth radii now.

![Folded light and single transits of KOI-5336.01, period 265.69688 days](KOI-5336.01_transit.svg)

## Who found it

- In the lists I searched, KOI-5336.01 was first listed by Kepler project.

Earlier work was searched on 2026-12-21, before the first publication on 2026-12-21 ([10.5281/zenodo.25510059](https://doi.org/10.5281/zenodo.25510059)).

## Why it was previously validated

- Kepler recorded 5 usable dips 265.6969 days apart. TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in Kepler light, 2 of 1343 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.23 percent. Full rule results are in [RULES.md](RULES.md).

## What is not established

- I did not measure a mass. The earlier validation rested on statistics, not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- Burke et al. (2019) built their Kepler noise sample on quiet G- and K-type dwarf stars (3900 to 6000 kelvin, log g above 3.8). This star is hotter (6298 kelvin), so that sample does not cover it directly.

## What others doubted, and what I found

- Valizadegan et al. (July 2023, Kepler quarters 1 to 17) gave KOI-5336.01 an ExoMiner score of 0.00666 (below the 0.5 limit), using the same Kepler light. A classifier score is not a false-positive probability, and Kepler final vetting lists it as a candidate (score 0.502). My Kepler instrumental-noise test gives 18.7 percent (above the 1 percent limit). My test on false positives with such scores is still open.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [KOI-5336_TIC-158316820.json](KOI-5336_TIC-158316820.json).
- Public light-curve file list: [KOI-5336_TIC-158316820_light-curve-files.csv](KOI-5336_TIC-158316820_light-curve-files.csv).
- Folded light and transit tables: [KOI-5336.01_transit_folded_light.csv](KOI-5336.01_transit_folded_light.csv) (the numbers of the picture), [KOI-5336.01_folded-light.csv](KOI-5336.01_folded-light.csv), [KOI-5336.01_transits.csv](KOI-5336.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: KOI-5336, KIC 6934045, TIC 158316820, Gaia DR3 and DR4 2105474061782186112, 2MASS J19071141+4225152.
- Alternate spellings: KOI5336, KIC-6934045, KIC6934045, TIC-158316820, TIC158316820.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, Kepler and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
