# TOI-2160.01: a statistically validated planet, 2.9 Earth radii, 2.2391 days (TIC 284477310)

TOI-2160.01 is a statistically validated planet around TOI-2160 (TIC 284477310), 242 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-2160.01 | 2.23905 | 2.95 | 3.5 % | 1.6 % | 0.79 % | validated |

![Folded light and single transits of TOI-2160.01, period 2.23905 days](TOI-2160.01_transit.svg)

## Who found it

- In the lists I searched, TOI-2160.01 was first listed by the TESS project on 2020-08-10 (UTC); newly validated here. Also listed by Martinho and Valizadegan in Zenodo record 17707413, 2025-12-10 (UTC); Lafarga and co-authors in Zenodo record 19661443, 2026-04-20 (UTC); Zenodo record 25446210, 2026-12-20 (UTC); 1 more in the star's record. The TESS mission's own signal search detected the signal too.

A search of 48 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 222 repeating dips of TOI-2160.01 every 2.23905 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.79 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Without the pixel-image check, TOI-2160.01 still has a false-positive probability of 0.88 percent and passes validation.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (3.5 %); Gaia's limits on unseen companions bring it down.
- TOI-2160.01 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found


TOI-2160.01 — 5 more findings (2 works) could count against it: the chance of another cause. My own measurements answer each one. Chance of another cause 0.7851%, below my limit of 1.5%. 15 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-2160_TIC-284477310.json](TOI-2160_TIC-284477310.json).
- Public light-curve file list: [TOI-2160_TIC-284477310_light-curve-files.csv](TOI-2160_TIC-284477310_light-curve-files.csv).
- Folded light and transit tables: [TOI-2160.01_transit_folded_light.csv](TOI-2160.01_transit_folded_light.csv) (the numbers of the picture), [TOI-2160.01_folded-light.csv](TOI-2160.01_folded-light.csv), [TOI-2160.01_transits.csv](TOI-2160.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-2160, TIC 284477310, Gaia DR3 and DR4 2141998360586355712, 2MASS J19243027+5652525, WISE J192430.24+565252.6.
- Alternate spellings: TOI2160, TIC-284477310, TIC284477310.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
