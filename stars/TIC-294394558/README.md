# TIC 294394558.02: a statistically validated planet, 3.4 Earth radii, 10.9005 days

TIC 294394558.02 is a statistically validated planet around TIC 294394558, 215 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 294394558.02 | 10.90047 | 3.43 | 0.86 % | 0.3 % | 0.16 % | validated |

![Folded light and single transits of TIC 294394558.02, period 10.90047 days](TIC-294394558.02_transit.svg)

## Who found it

- TIC 294394558.02 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user lafargamagro on 2026-08-27.

A search of 45 public lists and archives on 2026-12-28 found no earlier validation. Full results are in [record/prior.json](record/prior.json). SIMBAD, ESO and Gemini did not answer on 2026-12-28. AI readers also checked 6 earlier works for this signal, notably [Lafarga et al. 2026 (zenodo:19661442)](https://zenodo.org/records/19661443), [github:eumemic/exoplanets](https://github.com/eumemic/exoplanets/tree/e2eee928fd62), and found no prior validation.

## Why it passes as a planet

- Public TESS light curves show 25 repeating dips of TIC 294394558.02 every 10.90047 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets (exam 3 (TESS)), 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.16 percent. All 23 validation rules pass ([RULES.md](RULES.md)).

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ec5abc8efd5e/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-294394558.json](TIC-294394558.json).
- Public light-curve file list: [TIC-294394558_light-curve-files.csv](TIC-294394558_light-curve-files.csv).
- Folded light and transit tables: [TIC-294394558.02_folded-light.csv](TIC-294394558.02_folded-light.csv), [TIC-294394558.02_transits.csv](TIC-294394558.02_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ec5abc8efd5e/src/astronomy/again.py) (`python3 ../../programs/ec5abc8efd5e/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ec5abc8efd5e/src/astronomy/twice.py --odds .` (or [twice](../../programs/ec5abc8efd5e/tools/twice)).
- Star identifiers: TIC 294394558, TOI-6484, Gaia DR3 and DR4 5490834595214450432, 2MASS J07171759-5407028, WISE J071717.53-540702.2.
- Alternate spellings: TIC-294394558, TIC294394558, TOI6484.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2026-12-29: initial statistical validation of 1 planet. Earlier versions remain in the repository log and under their Zenodo DOIs.
