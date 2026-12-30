# TOI-761.02: a statistically validated planet, 1.2 Earth radii, 1.8321 days (TIC 165317334)

> Updated on 2026-12-30: added earlier doubt notes and measurements for TOI-761.02.

TOI-761.02 is a statistically validated planet around TOI-761 (TIC 165317334), 67 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-761.02 | 1.83212 | 1.19 | 4.5 % | 0.63 % | 0.42 % | validated |

![Folded light and single transits of TOI-761.02, period 1.83212 days](TOI-761.02_transit.svg)

## Who found it

- TOI-761.02 was first listed by TESS project on 2024-02-01.

A search of 47 public lists and archives on 2026-12-28 found no earlier validation. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO and Gemini did not answer on 2026-12-28. AI readers also checked 18 earlier works for this signal, notably [zenodo:18355194](https://zenodo.org/records/18355195), [zenodo:25446285](https://zenodo.org/records/25446286), and found no prior validation.

## Why it passes as a planet

- Public TESS light curves show 75 repeating dips of TOI-761.02 every 1.83212 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.42 percent. All 23 validation rules pass ([RULES.md](RULES.md)).

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (4.5 % and 1.3 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- One external automated catalogue flagged a signal here as doubtful without settling it.

## What others doubted, and what I found

- For TOI-761.02, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io) noted: from the folded light alone, other causes came out above the limit. I measure false-positive probability 0.42 percent and nearby false-positive probability 0 percent, with pixel images and Gaia data added.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/290daa199ebe/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-761_TIC-165317334.json](TOI-761_TIC-165317334.json).
- Public light-curve file list: [TOI-761_TIC-165317334_light-curve-files.csv](TOI-761_TIC-165317334_light-curve-files.csv).
- Folded light and transit tables: [TOI-761.02_folded-light.csv](TOI-761.02_folded-light.csv), [TOI-761.02_transits.csv](TOI-761.02_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/290daa199ebe/src/astronomy/again.py) (`python3 ../../programs/290daa199ebe/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/290daa199ebe/src/astronomy/twice.py --odds .` (or [twice](../../programs/290daa199ebe/tools/twice)).
- Star identifiers: TOI-761, TIC 165317334, Gaia DR3 and DR4 3460168250866990848, 2MASS J11570326-3806169, WISE J115703.16-380617.1.
- Alternate spellings: TOI761, TIC-165317334, TIC165317334.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2026-12-30: added earlier doubt notes and measurements for TOI-761.02. Earlier versions remain in the repository log.
