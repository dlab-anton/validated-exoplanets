# TIC 289833489.01: a statistically validated planet, 2.7 Earth radii, 4.3261 days

> Updated on 2026-12-31: added Gaia's single velocity measurements of the star; checked candidate listings, known planets and dip descriptions.

> Updated on 2026-12-31: corrected what other works say about the signal.

> Updated on 2026-12-31: corrected what a score of Lafarga et al. (2026) means; I had misread it.

> Updated on 2027-01-01: corrected who first listed the signal.

TIC 289833489.01 is a statistically validated planet around TIC 289833489, 178 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 289833489.01 | 4.32606 | 2.74 | 4.6 % | 1 % | 0.48 % | validated |

![Folded light and single transits of TIC 289833489.01, period 4.32606 days](TIC-289833489.01_transit.svg)

## Who found it

- In the lists I searched, TIC 289833489.01 was first listed by Lafarga and co-authors in Zenodo record 19661443, posted on 2026-04-20. On 2026-08-27, the Exoplanet Follow-up Observing Program (ExoFOP) user lafargamagro, from the same group, listed it again.

A search of 48 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28.

## Why it passes as a planet

- Public TESS light curves show 62 repeating dips of TIC 289833489.01 every 4.32606 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.48 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- Gaia's summary says that the star's velocity varies (the test of Katz et al. 2023). One of its 43 single speeds makes that (−231.9 ± 6.4 km/s, 155 km/s from the others); the other 42 agree within their errors (goodness 0.8; a star varies above 4). So I do not take it for a sign of a companion.
- With public TRICERATOPS alone it would not pass (4.6 % and 1.9 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TIC 289833489.01, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their classifier labels it real in the low signal-to-noise band, flagging a close neighbour.
- TIC 289833489.01, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their classifier gave a score of 0.705 and flagged a nearby star.
- TIC 289833489.01, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their classifier gave a score of 0.718 and flagged a nearby star.
- TIC 289833489.01, [Lafarga et al. (2026)](https://zenodo.org/records/19661443): they give it a score of 0.97 on a scale where 1 means a planet and 0 a false positive of the kind they did not simulate.
- TIC 289833489.01, [Lafarga et al. (2026)](https://zenodo.org/records/19661443): they leave a chance of 14 per cent that the light is lost on a nearby star.
- TIC 289833489.01, [Lafarga et al. (2026)](https://zenodo.org/records/19661443): their classifier scored it above 0.99, yet left it off their validated list.
- What I measure for TIC 289833489.01: false-positive probability 0.48 percent, nearby false-positive probability 0 percent, on-target probability 0.9997, signal-to-noise 13.0 sigma (`fpp_01.json`). All rules hold, also those for the source of the light, the strength of the signal and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-289833489.json](TIC-289833489.json).
- Public light-curve file list: [TIC-289833489_light-curve-files.csv](TIC-289833489_light-curve-files.csv).
- Folded light and transit tables: [TIC-289833489.01_transit_folded_light.csv](TIC-289833489.01_transit_folded_light.csv) (the numbers of the picture), [TIC-289833489.01_folded-light.csv](TIC-289833489.01_folded-light.csv), [TIC-289833489.01_transits.csv](TIC-289833489.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 289833489, Gaia DR3 and DR4 553366648730266240, 2MASS J04585839+7919174, WISE J045858.39+791917.8, APASS 60897240.
- Alternate spellings: TIC-289833489, TIC289833489.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 6, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
