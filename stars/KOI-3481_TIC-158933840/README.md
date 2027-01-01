# KOI-3481.01: a statistically validated planet, 2.5 Earth radii, 32.7071 days (TIC 158933840)

KOI-3481.01 is a statistically validated planet around KOI-3481 (KIC 8812045, TIC 158933840), 1668 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), Kepler and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| KOI-3481.01 | 32.70707 | 2.53 | 0.52 % | 0.37 % | 0.26 % | validated |

![Folded light and single transits of KOI-3481.01, period 32.70707 days](KOI-3481.01_transit.svg)

## Who found it

- In the lists I searched, KOI-3481.01 was first listed by Kepler project.

A search of 52 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Kepler recorded 37 usable dips for KOI-3481.01 (period 32.70707 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in Kepler light, 2 of 1343 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.26 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- KOI-3481.01, [A synthetic classifier of Kepler candidates](https://zenodo.org/records/20557165): their classifier calls the signal ambiguous.
- KOI-3481.01, [Morton et al. (2016)](https://zenodo.org/records/23751525) ([another record](https://ui.adsabs.harvard.edu/abs/2016ApJ...822...86M)): they give a false-positive probability of 1 percent and keep it a candidate.
- KOI-3481.01, [A calibrated regression on Kepler candidates](https://zenodo.org/records/25624622): the score for a planet lies in its uncertain range.
- KOI-3481.01, [Holczer et al. (2016)](https://ui.adsabs.harvard.edu/abs/2016ApJS..225....9H): their transit catalogue flags the dip as V-shaped.
- What I measure for KOI-3481.01: false-positive probability 0.26 percent, nearby false-positive probability 0 percent, on-target probability 0.9997, signal-to-noise 12.4 sigma (`fpp_01.json`). All rules hold, also those for the odds and the shape of the transit.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [KOI-3481_TIC-158933840.json](KOI-3481_TIC-158933840.json).
- Public light-curve file list: [KOI-3481_TIC-158933840_light-curve-files.csv](KOI-3481_TIC-158933840_light-curve-files.csv).
- Folded light and transit tables: [KOI-3481.01_transit_folded_light.csv](KOI-3481.01_transit_folded_light.csv) (the numbers of the picture), [KOI-3481.01_folded-light.csv](KOI-3481.01_folded-light.csv), [KOI-3481.01_transits.csv](KOI-3481.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: KOI-3481, KIC 8812045, TIC 158933840, Gaia DR3 and DR4 2127168044673646848, 2MASS J19162363+4501231.
- Alternate spellings: KOI3481, KIC-8812045, KIC8812045, TIC-158933840, TIC158933840.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, Kepler and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
