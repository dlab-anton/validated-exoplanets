# TIC 453624696: 2 statistically validated planets, .91 (7.4401 days), .93 (10.4836 days)

> Updated on 2026-12-31: checked candidate listings, known planets and dip descriptions.

TIC 453624696, 182 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 453624696.91 | 7.44014 | 3.17 | 1.1 % | 0.37 % | 0.21 % | validated |
| TIC 453624696.93 | 10.48358 | 2.56 | 1.8 % | 0.58 % | 0.32 % | validated |

![Folded light and single transits of TIC 453624696.91, period 7.44014 days](TIC-453624696.91_transit.svg)

![Folded light and single transits of TIC 453624696.93, period 10.48358 days](TIC-453624696.93_transit.svg)

## Who found it

- In the lists I searched, TIC 453624696.91 was first listed by AClaybrook/tess-planet-candidates on GitHub on 2026-12-13.
- TIC 453624696.93 was not in any public candidate list I searched.

A search of 43 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why these pass as planets

- Public TESS light curves show 15 dips of TIC 453624696.91 (7.44014 days) and 10 dips of TIC 453624696.93 (10.48358 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.21 percent and 0.32 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .93: with public TRICERATOPS alone it would not pass (1.8 % and 0.13 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TIC 453624696.91, [Claybrook (2026)](https://zenodo.org/records/25648885): the odds of a false alarm came out above the limit.
- TIC 453624696.91, [Claybrook (2026)](https://zenodo.org/records/25648885): the star varies from day to day, and single dips differ in depth.
- TIC 453624696.91, [Claybrook (2026)](https://zenodo.org/records/25648885): single dips differ in depth by more than the noise.
- What I measure for TIC 453624696.91: false-positive probability 0.21 percent, nearby false-positive probability 0 percent, on-target probability 0.9937, signal-to-noise 14.9 sigma (`fpp_91.json`). All rules hold, also those for the source of the light, the strength of the signal and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-453624696.json](TIC-453624696.json).
- Public light-curve file list: [TIC-453624696_light-curve-files.csv](TIC-453624696_light-curve-files.csv).
- Folded light and transit tables: [TIC-453624696.91_transit_folded_light.csv](TIC-453624696.91_transit_folded_light.csv) (the numbers of the picture), [TIC-453624696.91_folded-light.csv](TIC-453624696.91_folded-light.csv), [TIC-453624696.91_transits.csv](TIC-453624696.91_transits.csv), [TIC-453624696.93_transit_folded_light.csv](TIC-453624696.93_transit_folded_light.csv) (the numbers of the picture), [TIC-453624696.93_folded-light.csv](TIC-453624696.93_folded-light.csv), [TIC-453624696.93_transits.csv](TIC-453624696.93_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 453624696, Gaia DR3 and DR4 5230391111284230400, 2MASS J10250805-7203290, WISE J102507.96-720329.0, APASS 33797560.
- Alternate spellings: TIC-453624696, TIC453624696.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
