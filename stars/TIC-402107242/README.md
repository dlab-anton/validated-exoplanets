# TIC 402107242.01: a statistically validated planet, 4.3 Earth radii, 6.3905 days

TIC 402107242.01 is a statistically validated planet around TIC 402107242, 303 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 402107242.01 | 6.39054 | 4.26 | 2.5 % | 1.2 % | 0.74 % | validated |

![Folded light and single transits of TIC 402107242.01, period 6.39054 days](TIC-402107242.01_transit.svg)

## Who found it

- TIC 402107242.01 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user lafargamagro on 2026-08-27.

A search of 47 public lists and archives on 2026-12-28 found no earlier validation. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28. AI readers also checked 3 earlier works for this signal, notably [Lafarga et al. 2026 (zenodo:19661442)](https://zenodo.org/records/19661443), and found no prior validation.

## Why it passes as a planet

- Public TESS light curves show 18 repeating dips of TIC 402107242.01 every 6.39054 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets (exam 3 (TESS)), 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.74 percent. All 23 validation rules pass ([RULES.md](RULES.md)).

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.5 %); Gaia's limits on unseen companions bring it down.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/25932ac59c98/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-402107242.json](TIC-402107242.json).
- Public light-curve file list: [TIC-402107242_light-curve-files.csv](TIC-402107242_light-curve-files.csv).
- Folded light and transit tables: [TIC-402107242.01_folded-light.csv](TIC-402107242.01_folded-light.csv), [TIC-402107242.01_transits.csv](TIC-402107242.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/25932ac59c98/src/astronomy/again.py) (`python3 ../../programs/25932ac59c98/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/25932ac59c98/src/astronomy/twice.py --odds .` (or [twice](../../programs/25932ac59c98/tools/twice)).
- Star identifiers: TIC 402107242, Gaia DR3 and DR4 3474457985018941312, 2MASS J12094511-2813112, WISE J120945.08-281311.1, APASS 14370386.
- Alternate spellings: TIC-402107242, TIC402107242.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2026-12-29: initial statistical validation of 1 planet. Earlier versions remain in the repository log and under their Zenodo DOIs.
