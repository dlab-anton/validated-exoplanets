# TIC 201752349.01: a statistically validated planet, 2.5 Earth radii, 8.8034 days

TIC 201752349.01 is a statistically validated planet around TIC 201752349, 164 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 201752349.01 | 8.80342 | 2.54 | 1.7 % | 0.54 % | 0.27 % | validated |

![Folded light and single transits of TIC 201752349.01, period 8.80342 days](TIC-201752349.01_transit.svg)

## Who found it

- TIC 201752349.01 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user lafargamagro on 2026-08-27.

A search of 39 public lists and archives on 2026-12-28 found no earlier validation. Full results are in [record/prior.json](record/prior.json). SIMBAD, DataCite, Semantic Scholar, ESO and Gemini did not answer on 2026-12-28. AI readers also checked 3 earlier works for this signal, notably [Lafarga et al. 2026 (zenodo:19661442)](https://zenodo.org/records/19661443), and found no prior validation.

## Why it passes as a planet

- Public TESS light curves show 18 repeating dips of TIC 201752349.01 every 8.80342 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets (exam 3 (TESS)), 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.27 percent. All 23 validation rules pass ([RULES.md](RULES.md)).

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (1.7 %); Gaia's limits on unseen companions bring it down.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/25932ac59c98/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-201752349.json](TIC-201752349.json).
- Public light-curve file list: [TIC-201752349_light-curve-files.csv](TIC-201752349_light-curve-files.csv).
- Folded light and transit tables: [TIC-201752349.01_folded-light.csv](TIC-201752349.01_folded-light.csv), [TIC-201752349.01_transits.csv](TIC-201752349.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/25932ac59c98/src/astronomy/again.py) (`python3 ../../programs/25932ac59c98/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/25932ac59c98/src/astronomy/twice.py --odds .` (or [twice](../../programs/25932ac59c98/tools/twice)).
- Star identifiers: TIC 201752349, Gaia DR3 and DR4 4742738462905764992, 2MASS J02124184-5523179, WISE J021241.82-552318.6, APASS 27169752.
- Alternate spellings: TIC-201752349, TIC201752349.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2026-12-29: initial statistical validation of 1 planet. Earlier versions remain in the repository log and under their Zenodo DOIs.
