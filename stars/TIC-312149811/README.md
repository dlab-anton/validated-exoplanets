# TIC 312149811: 2 statistically validated planets, .91 (14.1346 days), .92 (23.6180 days)

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2026-12-31: says in the noise rule that the signal came from my own search.

> Updated on 2026-12-31: corrected who listed the signal first.

TIC 312149811, 76 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 312149811.91 | 14.13457 | 2.30 | 4.8 % | 0.92 % | 0.56 % | validated |
| TIC 312149811.92 | 23.61799 | 2.94 | 1.1 % | 0.19 % | 0.14 % | validated |

![Folded light and single transits of TIC 312149811.91, period 14.13457 days](TIC-312149811.91_transit.svg)

![Folded light and single transits of TIC 312149811.92, period 23.61799 days](TIC-312149811.92_transit.svg)

## Who found it

- In the lists I searched, TIC 312149811.91 was first listed by Martinho and Valizadegan on 2025-12-10 in Zenodo record 17707413, and again by AClaybrook/tess-planet-candidates on GitHub on 2026-12-13.
- In the lists I searched, TIC 312149811.92 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.

A search of 49 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why these pass as planets

- Public TESS light curves show 10 dips of TIC 312149811.91 (14.13457 days) and 5 dips of TIC 312149811.92 (23.61799 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.56 percent and 0.14 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Without the pixel-image check, TIC 312149811.91 still has a false-positive probability of 0.63 percent and passes validation.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .91: with public TRICERATOPS alone it would not pass (4.8 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TIC 312149811.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the odds of a false alarm came out above the limit.
- TIC 312149811.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): a weak second dip half an orbit later.
- TIC 312149811.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 312149811.92, [ExoMiner++ 2.0](https://zenodo.org/records/17707413): in sectors 57 and 58, signals on this star are labelled non-transiting with no period given.
- What I measure for TIC 312149811.92: false-positive probability 0.14 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 18.0 sigma (`fpp_92.json`). All rules hold, also those for a second dip, the source of the light, the strength of the signal, the period and the odds.
- TIC 312149811.91, [Claybrook (2026)](https://zenodo.org/records/25648885): the odds of a false alarm came out above the limit.
- TIC 312149811.91, [Claybrook (2026)](https://zenodo.org/records/25737370): their pixel test places the 14.1-day signal off the star.
- TIC 312149811.91, [Roske (2026)](https://zenodo.org/records/25647053): individual dips are thin, and a later Claybrook list puts the dimming off the star.
- TIC 312149811.91, [ExoMiner++ 2.0](https://zenodo.org/records/17707413): in sectors 57 and 58, signals on this star are labelled non-transiting with no period given.
- What I measure for TIC 312149811.91: false-positive probability 0.56 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 14.7 sigma (`fpp_91.json`). All rules hold, also those for the source of the light, the period and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-312149811.json](TIC-312149811.json).
- Public light-curve file list: [TIC-312149811_light-curve-files.csv](TIC-312149811_light-curve-files.csv).
- Folded light and transit tables: [TIC-312149811.91_transit_folded_light.csv](TIC-312149811.91_transit_folded_light.csv) (the numbers of the picture), [TIC-312149811.91_folded-light.csv](TIC-312149811.91_folded-light.csv), [TIC-312149811.91_transits.csv](TIC-312149811.91_transits.csv), [TIC-312149811.92_transit_folded_light.csv](TIC-312149811.92_transit_folded_light.csv) (the numbers of the picture), [TIC-312149811.92_folded-light.csv](TIC-312149811.92_folded-light.csv), [TIC-312149811.92_transits.csv](TIC-312149811.92_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 312149811, HD 232252, HIP 3279, Gaia DR3 and DR4 418488045529298816, 2MASS J00414719+5540564.
- Alternate spellings: TIC-312149811, TIC312149811, HD-232252, HD232252, HIP-3279, HIP3279.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
