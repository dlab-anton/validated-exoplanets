# TIC 270771873: 2 statistically validated planets, .91 (2.3310 days), .92 (6.3566 days)

TIC 270771873, 193 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 270771873.91 | 2.33104 | 2.56 | 2.8 % | 0.85 % | 0.4 % | validated |
| TIC 270771873.92 | 6.35657 | 2.57 | 2.2 % | 0.64 % | 0.3 % | validated |

![Folded light and single transits of TIC 270771873.91, period 2.33104 days](TIC-270771873.91_transit.svg)

![Folded light and single transits of TIC 270771873.92, period 6.35657 days](TIC-270771873.92_transit.svg)

## Who found it

- In the lists I searched, TIC 270771873.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.
- In the lists I searched, TIC 270771873.92 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.

A search of 51 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why these pass as planets

- Public TESS light curves show 26 dips of TIC 270771873.91 (2.33104 days) and 12 dips of TIC 270771873.92 (6.35657 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.4 percent and 0.3 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .91: with public TRICERATOPS alone it would not pass (2.8 % and 0.28 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- For .92: with public TRICERATOPS alone it would not pass (2.2 % and 0.29 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- One external automated catalogue flagged a signal here as doubtful without settling it.

## What others doubted, and what I found

- TIC 270771873.92, [Claybrook (2026)](https://zenodo.org/records/25560509): their automated check flags a concern and gives a false-positive probability of 0.0178.
- TIC 270771873.92, [Claybrook (2026)](https://zenodo.org/records/25648885): their pixel test is not clear.
- TIC 270771873.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): a neighbouring star is close enough to be the source of the dip.
- TIC 270771873.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 270771873.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets), [Claybrook (2026)](https://zenodo.org/records/25648885): the odds of a false alarm came out above the limit.
- What I measure for TIC 270771873.92: false-positive probability 0.3 percent, nearby false-positive probability 2.3e-08 percent, on-target probability 0.9999, signal-to-noise 10.2 sigma (`fpp_92.json`). All rules hold, also those for the source of the light and the odds.
- TIC 270771873.91, [Claybrook (2026)](https://zenodo.org/records/25560509): their automated check flags a concern and gives a false-positive probability of 0.0282.
- TIC 270771873.91, [Claybrook (2026)](https://zenodo.org/records/25648885): their pixel test is not clear.
- TIC 270771873.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): a neighbouring star is close enough to be the source of the dip.
- TIC 270771873.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 270771873.91, [Claybrook (2026)](https://zenodo.org/records/25648885), [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the odds of a false alarm came out above the limit.
- What I measure for TIC 270771873.91: false-positive probability 0.4 percent, nearby false-positive probability 9.7e-07 percent, on-target probability 0.9994, signal-to-noise 13.7 sigma (`fpp_91.json`). All rules hold, also those for the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-270771873.json](TIC-270771873.json).
- Public light-curve file list: [TIC-270771873_light-curve-files.csv](TIC-270771873_light-curve-files.csv).
- Folded light and transit tables: [TIC-270771873.91_transit_folded_light.csv](TIC-270771873.91_transit_folded_light.csv) (the numbers of the picture), [TIC-270771873.91_folded-light.csv](TIC-270771873.91_folded-light.csv), [TIC-270771873.91_transits.csv](TIC-270771873.91_transits.csv), [TIC-270771873.92_transit_folded_light.csv](TIC-270771873.92_transit_folded_light.csv) (the numbers of the picture), [TIC-270771873.92_folded-light.csv](TIC-270771873.92_folded-light.csv), [TIC-270771873.92_transits.csv](TIC-270771873.92_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 270771873, Gaia DR3 and DR4 3843814344861257088, 2MASS J09112132+0209404, WISE J091121.31+020940.1, TYC 0227-00286-1.
- Alternate spellings: TIC-270771873, TIC270771873.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
