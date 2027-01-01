# TOI-215.01: a statistically validated planet, 3.2 Earth radii, 26.2852 days (TIC 231912935)

TOI-215.01 is a statistically validated planet around TOI-215 (TIC 231912935), 167 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-215.01 | 26.28519 | 3.16 | 1.7 % | 0.66 % | 0.37 % | validated |

![Folded light and single transits of TOI-215.01, period 26.28519 days](TOI-215.01_transit.svg)

## Who found it

- In the lists I searched, TOI-215.01 was first listed by the TESS project on 2018-11-14 (UTC); newly validated here. Also listed by Cacciapuoti et al. 2022; Martinho and Valizadegan in Zenodo record 17707413, 2025-12-10 (UTC). The TESS mission's own signal search detected the signal too.

A search of 42 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 9 repeating dips of TOI-215.01 every 26.28519 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.37 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (1.7 %); Gaia's limits on unseen companions bring it down.
- One external automated catalogue flagged a signal here as doubtful without settling it.

## What others doubted, and what I found

- Giacalone et al. (January 2021, TESS sectors 1 to 26) gave TOI-215.01 a false-positive probability of 0.23 (limit 0.015). I use 7 newer TESS sectors (2 to 9 transits, signal-to-noise ratio 7.9 to 14.1), pixel images excluding 7 neighbours, and Gaia companion limits.
- TOI-215.01, [Giacalone et al. (2021)](<https://ui.adsabs.harvard.edu/abs/2021AJ....161...24G>): chance of another cause 0.23, above my limit of 0.015. ([source](record/finding_sources.json))
- TOI-215.01, [TRICERATOPS predictions for 384 TOIs (Giacalone+, 2021)](<https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/AJ/161/24/table7>): chance of another cause 0.23, above my limit of 0.015. ([source](record/finding_sources.json))
- TOI-215.01, [Vetting of 384 TESS objects of interest with TRICERATOPS and statistical validation of 12…](<https://ui.adsabs.harvard.edu/abs/2021AJ....161...24G>): chance of another cause 0.23, above my limit of 0.015. ([source](record/finding_sources.json))
- TOI-215.01, [The Bayesian Exoplanets catalogue](<https://bayesianexoplanets.github.io>): chance of another cause 0.01764, above my limit of 0.015. ([source](record/finding_sources.json))
- What I measure for TOI-215.01: chance of another cause 0.3727%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))

TOI-215.01 — 3 more findings (3 works) could count against it: the chance of another cause. My own measurements answer each one. 14 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-215_TIC-231912935.json](TOI-215_TIC-231912935.json).
- Public light-curve file list: [TOI-215_TIC-231912935_light-curve-files.csv](TOI-215_TIC-231912935_light-curve-files.csv).
- Folded light and transit tables: [TOI-215.01_transit_folded_light.csv](TOI-215.01_transit_folded_light.csv) (the numbers of the picture), [TOI-215.01_folded-light.csv](TOI-215.01_folded-light.csv), [TOI-215.01_transits.csv](TOI-215.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-215, TIC 231912935, Gaia DR3 and DR4 4900600363827037184, 2MASS J00291632-6347262, WISE J002916.32-634726.1.
- Alternate spellings: TOI215, TIC-231912935, TIC231912935.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
