# TIC 56889563.01: a statistically validated planet, 7.5 Earth radii, 7.4060 days

> Updated on 2026-12-31: checked candidate listings, known planets and dip descriptions.

> Updated on 2026-12-31: corrected who listed the signal first.

TIC 56889563.01 is a statistically validated planet around TIC 56889563 (EPIC 208690550), 407 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 56889563.01 | 7.40603 | 7.48 | 13 % | 0.71 % | 0.4 % | validated |

![Folded light and single transits of TIC 56889563.01, period 7.40603 days](TIC-56889563.01_transit.svg)

## Who found it

- In the lists I searched, TIC 56889563.01 was first listed by Martinho and Valizadegan on 2025-12-10 in Zenodo record 17707413, and again by the Exoplanet Follow-up Observing Program (ExoFOP) user lafargamagro on 2026-08-27.

A search of 49 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28. AI readers also checked 5 earlier works for this signal, notably [Lafarga et al. 2026 (zenodo:19661442)](https://zenodo.org/records/19661443), and found no prior validation.

## Why it passes as a planet

- Public TESS light curves show 11 repeating dips of TIC 56889563.01 every 7.40603 days. One dip of TIC 56889563.01, on barycentric Julian day 2460261.97, reads 4,935 ± 517 parts per million where the others give 2,463. Something else may overlap it, or the dip may be missing.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.4 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (13 % and 11 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-56889563.json](TIC-56889563.json).
- Public light-curve file list: [TIC-56889563_light-curve-files.csv](TIC-56889563_light-curve-files.csv).
- Folded light and transit tables: [TIC-56889563.01_transit_folded_light.csv](TIC-56889563.01_transit_folded_light.csv) (the numbers of the picture), [TIC-56889563.01_folded-light.csv](TIC-56889563.01_folded-light.csv), [TIC-56889563.01_transits.csv](TIC-56889563.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 56889563, EPIC 208690550, Gaia DR3 and DR4 3378632621786585984, 2MASS J06454373+2156085, WISE J064543.74+215608.8.
- Alternate spellings: TIC-56889563, TIC56889563, EPIC-208690550, EPIC208690550.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
