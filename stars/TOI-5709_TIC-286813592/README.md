# TOI-5709.01: a statistically validated planet, 1.4 Earth radii, 3.3811 days (TIC 286813592)

TOI-5709.01 is a statistically validated planet around TOI-5709 (TIC 286813592), 45 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-5709.01 | 3.38107 | 1.38 | 5.3 % | 0.71 % | 0.57 % | validated |

![Folded light and single transits of TOI-5709.01, period 3.38107 days](TOI-5709.01_transit.svg)

## Who found it

- TOI-5709.01 was first listed by TESS project on 2022-08-18.

A search of 50 public lists and archives on 2026-12-28 found no earlier validation. Full results are in [record/prior.json](record/prior.json). SIMBAD, ESO, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28. AI readers also checked 18 earlier works for this signal, notably [zenodo:18355194](https://zenodo.org/records/18355195), [github:oliverdonaldson/exoplanet-hunter](https://github.com/OliverDonaldson/exoplanet-hunter/blob/a5faabce10b3f306dc858ff5f1302e7f7e5a82d3/docs/high_confidence_candidates.csv), and found no prior validation.

## Why it passes as a planet

- Public TESS light curves show 29 repeating dips of TOI-5709.01 every 3.38107 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets (exam 2), 1 of 812 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.57 percent. All 23 validation rules pass ([RULES.md](RULES.md)).

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (5.3 % and 0.38 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ec5abc8efd5e/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-5709_TIC-286813592.json](TOI-5709_TIC-286813592.json).
- Public light-curve file list: [TOI-5709_TIC-286813592_light-curve-files.csv](TOI-5709_TIC-286813592_light-curve-files.csv).
- Folded light and transit tables: [TOI-5709.01_folded-light.csv](TOI-5709.01_folded-light.csv), [TOI-5709.01_transits.csv](TOI-5709.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ec5abc8efd5e/src/astronomy/again.py) (`python3 ../../programs/ec5abc8efd5e/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ec5abc8efd5e/src/astronomy/twice.py --odds .` (or [twice](../../programs/ec5abc8efd5e/tools/twice)).
- Star identifiers: TOI-5709, EPIC 248939623, TIC 286813592, Gaia DR3 and DR4 3969222412037877760, 2MASS J10583565+1437259.
- Alternate spellings: TOI5709, EPIC-248939623, EPIC248939623, TIC-286813592, TIC286813592.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2026-12-29: initial statistical validation of 1 planet. Earlier versions remain in the repository log and under their Zenodo DOIs.
