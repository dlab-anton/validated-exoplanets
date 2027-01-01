# EPIC 246261316.01: a statistically validated planet, 2.6 Earth radii, 4.6958 days (TIC 398573061)

EPIC 246261316.01 is a statistically validated planet around EPIC 246261316 (TIC 398573061), 364 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 246261316.01 | 4.69584 | 2.55 | 2.6 % | 1.1 % | 0.53 % | validated |

![Folded light and single transits of EPIC 246261316.01, period 4.69584 days](EPIC-246261316.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 246261316.01 was first listed by Dattilo and co-authors on 2019-03-25.

A search of 51 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- K2 recorded 18 usable dips for EPIC 246261316.01 (period 4.69584 days). TESS could not show their recurrence. I left out 4 K2 measurements because extra light across the whole image added more brightness inside the star's patch than one dip can bear.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.53 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.6 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- EPIC 246261316.01, [ExoFOP-K2 observing note (2017-08-17) (2017)](<https://exofop.ipac.caltech.edu/tess/edit_obsnotes.php?id=398573061>): “possible high impact planet candidate or binary” (note 28830). ([source](record/finding_sources.json))
- What I measure for EPIC 246261316.01: Gaia motion error for one star 1.004, below my limit of 1.4. No individual speeds in the record. ([source](record/finding_sources.json))

EPIC 246261316.01 — 1 more finding (1 work) could count against it: the shape of the dip. My own measurements answer it. Star density from the dip 1.732 g/cm³. Star density from the record 2.553 g/cm³. 7 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-246261316_TIC-398573061.json](EPIC-246261316_TIC-398573061.json).
- Public light-curve file list: [EPIC-246261316_TIC-398573061_light-curve-files.csv](EPIC-246261316_TIC-398573061_light-curve-files.csv).
- Folded light and transit tables: [EPIC-246261316.01_transit_folded_light.csv](EPIC-246261316.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-246261316.01_folded-light.csv](EPIC-246261316.01_folded-light.csv), [EPIC-246261316.01_transits.csv](EPIC-246261316.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 246261316, TIC 398573061, Gaia DR3 and DR4 2639417798946571648, 2MASS J23344984-0350058, WISE J233449.85-035005.8.
- Alternate spellings: EPIC-246261316, EPIC246261316, TIC-398573061, TIC398573061.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
