# TOI-2144.01: a statistically validated planet, 2.6 Earth radii, 37.3415 days (TIC 428988981)

> Updated on 2026-12-31: wrote down that the star is listed in a wide pair.

TOI-2144.01 is a statistically validated planet around TOI-2144 (TIC 428988981), 105 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-2144.01 | 37.34152 | 2.57 | 1.8 % | 0.39 % | 0.21 % | validated |

![Folded light and single transits of TOI-2144.01, period 37.34152 days](TOI-2144.01_transit.svg)

## Who found it

- In the lists I searched, TOI-2144.01 was first listed by TESS project on 2020-08-07.

A search of 48 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, DataCite, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 8 repeating dips of TOI-2144.01 every 37.34152 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.21 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (1.8 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-2144.01, [Collier and Derfer (2026)](https://auto-fpp.com/): the odds of a false alarm came out above the limit.
- TOI-2144.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): the dip is too weak in the slow images to say which star it comes from.
- TOI-2144.01, [ExoMiner++ 2.0](https://zenodo.org/records/18355195): the score for a planet is low or unsure.
- TOI-2144.01, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/): odd and even transits may differ in depth.
- TOI-2144.01, [Zenodo record 14906878](https://zenodo.org/records/14906878), [transit-trials](https://github.com/derek/transit-trials), [Michel and Mugrauer (2023)](https://ui.adsabs.harvard.edu/abs/2023AN....34430055M), [Christian et al. (2022)](https://ui.adsabs.harvard.edu/abs/2022AJ....163..207C): a second star moves with this one and shares its TESS pixel.
- What I measure for TOI-2144.01: false-positive probability 0.21 percent, nearby false-positive probability 2.2e-05 percent, on-target probability 0.9999, signal-to-noise 18.3 sigma (`fpp_01.json`). All rules hold, also those for odd and even transits, the source of the light, the strength of the signal and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-2144_TIC-428988981.json](TOI-2144_TIC-428988981.json).
- Public light-curve file list: [TOI-2144_TIC-428988981_light-curve-files.csv](TOI-2144_TIC-428988981_light-curve-files.csv).
- Folded light and transit tables: [TOI-2144.01_transit_folded_light.csv](TOI-2144.01_transit_folded_light.csv) (the numbers of the picture), [TOI-2144.01_folded-light.csv](TOI-2144.01_folded-light.csv), [TOI-2144.01_transits.csv](TOI-2144.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-2144, TIC 428988981, Gaia DR3 and DR4 2283059483316155136, 2MASS J23210037+7926293, WISE J232100.59+792630.0.
- Alternate spellings: TOI2144, TIC-428988981, TIC428988981.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
