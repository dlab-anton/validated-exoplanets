# EPIC 246356732.01: a statistically validated planet, 2.4 Earth radii, 13.9133 days (TIC 301138749)

> Updated on 2027-01-01: corrected who first listed the signal.

EPIC 246356732.01 is a statistically validated planet around EPIC 246356732 (TIC 301138749), 448 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 246356732.01 | 13.91329 | 2.39 | 3.3 % | 1.7 % | 1 % | validated |

![Folded light and single transits of EPIC 246356732.01, period 13.91329 days](EPIC-246356732.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 246356732.01 was first listed by zoo3hans on Zooniverse on 2018-05-26 (UTC, https://www.zooniverse.org/projects/ianc2/exoplanet-explorers/talk/785/525112?comment=1076819); newly validated here. Also listed by Zink et al. 2019, 2019-03-01 (UTC).

A search of 51 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- K2 recorded 5 usable dips 13.9133 days apart. TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (3.3 %); Gaia's limits on unseen companions bring it down.
- EPIC 246356732.01 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## Other listings


EPIC 246356732.01 — I found 6 other entries. None raises a further objection. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-246356732_TIC-301138749.json](EPIC-246356732_TIC-301138749.json).
- Public light-curve file list: [EPIC-246356732_TIC-301138749_light-curve-files.csv](EPIC-246356732_TIC-301138749_light-curve-files.csv).
- Folded light and transit tables: [EPIC-246356732.01_transit_folded_light.csv](EPIC-246356732.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-246356732.01_folded-light.csv](EPIC-246356732.01_folded-light.csv), [EPIC-246356732.01_transits.csv](EPIC-246356732.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 246356732, TIC 301138749, Gaia DR3 and DR4 2637916725056183552, 2MASS J23192348-0156262, WISE J231923.48-015626.2.
- Alternate spellings: EPIC-246356732, EPIC246356732, TIC-301138749, TIC301138749.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: corrected who first listed the signal; said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
