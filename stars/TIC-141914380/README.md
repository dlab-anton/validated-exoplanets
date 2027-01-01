# TIC 141914380.91: a statistically validated planet, 2.5 Earth radii, 3.9020 days

> Updated on 2026-12-31: wrote down that the star is listed in a wide pair.

TIC 141914380.91 is a statistically validated planet around TIC 141914380, 266 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 141914380.91 | 3.90196 | 2.53 | 1.9 % | 0.75 % | 0.42 % | validated |

![Folded light and single transits of TIC 141914380.91, period 3.90196 days](TIC-141914380.91_transit.svg)

## Who found it

- In the lists I searched, TIC 141914380.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.

A search of 42 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 219 repeating dips of TIC 141914380.91 every 3.90196 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images rule out 85 of 87 nearby stars as the source of the dip. The false-positive probability counts the others.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.42 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (1.9 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TIC 141914380.91, [Claybrook (2026)](https://zenodo.org/records/25648885): the odds of a false alarm came out above the limit.
- TIC 141914380.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): a neighbouring star is close enough to be the source of the dip.
- TIC 141914380.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 141914380.91, [El-Badry et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021MNRAS.506.2269E): a second star moves with this one and shares its TESS pixel.
- What I measure for TIC 141914380.91: false-positive probability 0.42 percent, nearby false-positive probability 0.0021 percent, on-target probability 0.5053, signal-to-noise 18.5 sigma (`fpp_91.json`). All rules hold, also those for the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-141914380.json](TIC-141914380.json).
- Public light-curve file list: [TIC-141914380_light-curve-files.csv](TIC-141914380_light-curve-files.csv).
- Folded light and transit tables: [TIC-141914380.91_transit_folded_light.csv](TIC-141914380.91_transit_folded_light.csv) (the numbers of the picture), [TIC-141914380.91_folded-light.csv](TIC-141914380.91_folded-light.csv), [TIC-141914380.91_transits.csv](TIC-141914380.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 141914380, Gaia DR3 and DR4 5266265529999965440, 2MASS J06194098-7207221, WISE J061941.03-720722.3, APASS 33615077.
- Alternate spellings: TIC-141914380, TIC141914380.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
