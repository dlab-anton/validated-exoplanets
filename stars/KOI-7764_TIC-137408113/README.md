# WITHDRAWN: KOI-7764.01: validation withdrawn, 2.4 Earth radii, 227.8020 days (TIC 137408113)

> **KOI-7764.01 was withdrawn on 2026-12-31.** My own check found that my rules lacked a test for instrumental noise in Kepler light (Burke et al. 2019). My earlier tests used planted planets, so they could not show how often noise imitates one. Here that chance is 6.85 percent (0.0685), above my 1 percent limit. KOI-7764.01 returns to candidate status, though it may well be a real planet. Two Kepler planets fail this test, and no other public planet changes: 712 validated planets become 710. The earlier record stays below and nothing was deleted.

> Updated on 2026-12-31: named refereed odds from published vetting tables.

I have withdrawn the earlier statistical validation for KOI-7764 (KIC 6124137, TIC 137408113), 1361 parsecs away, from the Transiting Exoplanet Survey Satellite (TESS) and Kepler; this page keeps the record.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| KOI-7764.01 | 227.80202 | 2.38 | 0.48 % | 0.36 % | 0.29 % | withdrawn |

![Folded light and single transits of KOI-7764.01, period 227.80202 days](KOI-7764.01_transit.svg)

## Who found it

- In the lists I searched, KOI-7764.01 was first listed by Kepler project.

A search of 53 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it was previously validated

- Kepler recorded 6 usable dips 227.8020 days apart. TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in Kepler light, 2 of 1343 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.29 percent. Full rule results are in [RULES.md](RULES.md).

## What is not established

- I did not measure a mass. The earlier validation rested on statistics, not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- Burke et al. (2019) built their Kepler noise sample on quiet G- and K-type dwarf stars (3900 to 6000 kelvin, log g above 3.8). This star is hotter (6227 kelvin), so that sample does not cover it directly.

## What others doubted, and what I found

- Valizadegan et al. (July 2023, Kepler quarters 1 to 17) gave KOI-7764.01 an ExoMiner score of 0.257 (below the 0.5 limit), using the same Kepler light. A classifier score is not a false-positive probability, and Kepler final vetting lists it as a candidate (score 0.991). My Kepler instrumental-noise test gives 6.85 percent (above the 1 percent limit). My test on false positives with such scores is still open.
- KOI-7764.01, [ExoVet-AgentBench](https://zenodo.org/records/24713575): their fixed-rule classifier rates it 0.449 and labels it a non-candidate.
- KOI-7764.01, [A synthetic classifier of Kepler candidates](https://zenodo.org/records/20557165), [Virtual Lab: Eksoplanet](https://zenodo.org/records/25200670), [ExoMiner++ 2.0](https://zenodo.org/records/18355195): the score for a planet is low or unsure.
- KOI-7764.01, [A calibrated regression on Kepler candidates](https://zenodo.org/records/25624622): the score for a planet lies in its uncertain range.
- KOI-7764.01, [macrogrants/skydex](https://github.com/macrogrants/skydex): a fainter neighbouring star lies 3.4 arcseconds away.
- What I measure for KOI-7764.01: false-positive probability 0.29 percent, nearby false-positive probability 0.00021 percent, on-target probability 0.9997, signal-to-noise 8.2 sigma (`fpp_01.json`). Not all rules hold: "the dip is not instrumental noise" does not (see [RULES.md](RULES.md)).

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [KOI-7764_TIC-137408113.json](KOI-7764_TIC-137408113.json).
- Public light-curve file list: [KOI-7764_TIC-137408113_light-curve-files.csv](KOI-7764_TIC-137408113_light-curve-files.csv).
- Folded light and transit tables: [KOI-7764.01_transit_folded_light.csv](KOI-7764.01_transit_folded_light.csv) (the numbers of the picture), [KOI-7764.01_folded-light.csv](KOI-7764.01_folded-light.csv), [KOI-7764.01_transits.csv](KOI-7764.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: KOI-7764, KIC 6124137, TIC 137408113, Gaia DR3 and DR4 2101648482874276608, 2MASS J19280251+4128015.
- Alternate spellings: KOI7764, KIC-6124137, KIC6124137, TIC-137408113, TIC137408113.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, Kepler and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
