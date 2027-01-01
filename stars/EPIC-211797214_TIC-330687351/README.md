# EPIC 211797214.92: a statistically validated planet, 2.2 Earth radii, 15.5648 days (TIC 330687351)

EPIC 211797214.92 is a statistically validated planet around EPIC 211797214 (TIC 330687351), 272 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 211797214.92 | 15.56478 | 2.17 | 5.1 % | 1.7 % | 1.2 % | validated |

![Folded light and single transits of EPIC 211797214.92, period 15.56478 days](EPIC-211797214.92_transit.svg)

## Who found it

- In the lists I searched, EPIC 211797214.92 was first listed by Zenodo record 24440416 on 2026-11-22 (UTC); newly validated here. Also listed by the Marion Survey (Jason Peyton) on GitHub, 2026-12-25 (UTC).

A search of 45 public lists and archives on 2027-01-01 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). OpenAlex, HAL, NASA Technical Reports Server, DataCite, Europe PMC, Semantic Scholar, ESO, DACE and Gemini did not answer on 2027-01-01.

## Why it passes as a planet

- K2 recorded 5 usable dips 15.5648 days apart. TESS could not show their recurrence. I left out 3 K2 measurements because extra light across the whole image added more brightness inside the star's patch than one dip can bear.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1.2 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (5.1 %); Gaia's limits on unseen companions bring it down.
- EPIC 211797214.92 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-211797214_TIC-330687351.json](EPIC-211797214_TIC-330687351.json).
- Public light-curve file list: [EPIC-211797214_TIC-330687351_light-curve-files.csv](EPIC-211797214_TIC-330687351_light-curve-files.csv).
- Folded light and transit tables: [EPIC-211797214.92_transit_folded_light.csv](EPIC-211797214.92_transit_folded_light.csv) (the numbers of the picture), [EPIC-211797214.92_folded-light.csv](EPIC-211797214.92_folded-light.csv), [EPIC-211797214.92_transits.csv](EPIC-211797214.92_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 211797214, TIC 330687351, Gaia DR3 and DR4 611237416032454272, 2MASS J09055119+1716361, WISE J090551.20+171635.6.
- Alternate spellings: EPIC-211797214, EPIC211797214, TIC-330687351, TIC330687351.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
