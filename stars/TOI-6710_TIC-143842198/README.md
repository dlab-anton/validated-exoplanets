# TOI-6710.01: a statistically validated planet, 1.4 Earth radii, 2.0671 days (TIC 143842198)

TOI-6710.01 is a statistically validated planet around TOI-6710 (TIC 143842198), 75 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-6710.01 | 2.06712 | 1.41 | 7.7 % | 1.7 % | 1.2 % | validated |

![Folded light and single transits of TOI-6710.01, period 2.06712 days](TOI-6710.01_transit.svg)

## Who found it

- TOI-6710.01 was first listed by TESS project on 2023-10-05.

A search of 45 public lists and archives on 2026-12-28 found no earlier validation. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO and Gemini did not answer on 2026-12-28. AI readers also checked 17 earlier works for this signal, notably [zenodo:18355194](https://zenodo.org/records/18355195), [zenodo:25446285](https://zenodo.org/records/25446286), and found no prior validation.

## Why it passes as a planet

- Public TESS light curves show 87 repeating dips of TOI-6710.01 every 2.06712 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets (exam 3 (TESS)), 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1.2 percent. All 23 validation rules pass ([RULES.md](RULES.md)).

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (7.7 % and 1.2 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- TOI-6710.01 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- For TOI-6710.01, [zenodo:25532748](https://zenodo.org/records/25532749) (2026-12-23) noted: undecided in a machine-learning ranking (planet chance 0.38). I measure false-positive probability 1.2 percent, nearby false-positive probability 7.7e-05 percent, signal-to-noise 14.4 sigma (`fpp_01.json`). These data cannot settle it.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ec5abc8efd5e/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-6710_TIC-143842198.json](TOI-6710_TIC-143842198.json).
- Public light-curve file list: [TOI-6710_TIC-143842198_light-curve-files.csv](TOI-6710_TIC-143842198_light-curve-files.csv).
- Folded light and transit tables: [TOI-6710.01_folded-light.csv](TOI-6710.01_folded-light.csv), [TOI-6710.01_transits.csv](TOI-6710.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ec5abc8efd5e/src/astronomy/again.py) (`python3 ../../programs/ec5abc8efd5e/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ec5abc8efd5e/src/astronomy/twice.py --odds .` (or [twice](../../programs/ec5abc8efd5e/tools/twice)).
- Star identifiers: TOI-6710, TIC 143842198, Gaia DR3 and DR4 5532298102112804480, 2MASS J07553989-4321238, WISE J075539.89-432124.0.
- Alternate spellings: TOI6710, TIC-143842198, TIC143842198.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2026-12-29: initial statistical validation of 1 planet. Earlier versions remain in the repository log and under their Zenodo DOIs.
