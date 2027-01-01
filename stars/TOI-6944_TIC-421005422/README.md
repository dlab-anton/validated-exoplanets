# TOI-6944.01: a statistically validated planet, 2.7 Earth radii, 12.3027 days (TIC 421005422)

> Updated on 2026-12-31: corrected what other works say about the signal.

> Updated on 2026-12-31: corrected what a score of Lafarga et al. (2026) means; I had misread it.

> Updated on 2026-12-31: removed a remark that the scores of Lafarga et al. (2026) do not support.

TOI-6944.01 is a statistically validated planet around TOI-6944 (TIC 421005422), 122 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-6944.01 | 12.30274 | 2.66 | 3.1 % | 0.81 % | 0.47 % | validated |

![Folded light and single transits of TOI-6944.01, period 12.30274 days](TOI-6944.01_transit.svg)

## Who found it

- In the lists I searched, TOI-6944.01 was first listed by TESS project on 2024-02-29.

A search of 51 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 5 repeating dips of TOI-6944.01 every 12.30274 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.47 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (3.1 % and 0.39 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-6944.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286), [eumemic/exoplanets](https://github.com/eumemic/exoplanets): a neighbouring star is close enough to be the source of the dip.
- TOI-6944.01, [ad_astra](https://github.com/mariyaholic/ad_astra): an automated check came to no result or did not find the signal again.
- TOI-6944.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- TOI-6944.01, [Collier and Derfer (2026)](https://auto-fpp.com/): their table flags a problem with the quality of the data.
- TOI-6944.01, [Lafarga et al. (2026)](https://zenodo.org/records/19661443): they give it a score of 0.98 on a scale where 1 means a planet and 0 a false positive of the kind they did not simulate.
- What I measure for TOI-6944.01: false-positive probability 0.47 percent, nearby false-positive probability 0 percent, on-target probability 0.9999, signal-to-noise 13.5 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-6944_TIC-421005422.json](TOI-6944_TIC-421005422.json).
- Public light-curve file list: [TOI-6944_TIC-421005422_light-curve-files.csv](TOI-6944_TIC-421005422_light-curve-files.csv).
- Folded light and transit tables: [TOI-6944.01_transit_folded_light.csv](TOI-6944.01_transit_folded_light.csv) (the numbers of the picture), [TOI-6944.01_folded-light.csv](TOI-6944.01_folded-light.csv), [TOI-6944.01_transits.csv](TOI-6944.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-6944, TIC 421005422, Gaia DR3 and DR4 3155597379582329984, 2MASS J07274276+0958105, WISE J072742.74+095810.4.
- Alternate spellings: TOI6944, TIC-421005422, TIC421005422.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
