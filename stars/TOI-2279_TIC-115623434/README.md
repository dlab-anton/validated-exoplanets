# TOI-2279.01: a statistically validated planet, 2.3 Earth radii, 3.1434 days (TIC 115623434)

> Updated on 2026-12-31: wrote down that the star is listed in a wide pair.

TOI-2279.01 is a statistically validated planet around TOI-2279 (TIC 115623434), 94 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-2279.01 | 3.14343 | 2.28 | 3.4 % | 0.81 % | 0.48 % | validated |

![Folded light and single transits of TOI-2279.01, period 3.14343 days](TOI-2279.01_transit.svg)

## Who found it

- In the lists I searched, TOI-2279.01 was first listed by TESS project on 2020-09-30.

A search of 48 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, DataCite, Semantic Scholar, DACE and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 57 repeating dips of TOI-2279.01 every 3.14343 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images rule out 9 of 10 nearby stars as the source of the dip. The false-positive probability counts the other one.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.48 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (3.4 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-2279.01, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/): the star varies.
- TOI-2279.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286), [Guerrero et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021ApJS..254...39G): a neighbouring star is close enough to be the source of the dip.
- TOI-2279.01, [ExoMiner++ 2.0](https://zenodo.org/records/18355195): the score for a planet is low or unsure.
- TOI-2279.01, [Zenodo record 14906878](https://zenodo.org/records/14906878), [Behmard et al. (2022)](https://ui.adsabs.harvard.edu/abs/2022AJ....163..160B), [Michel and Mugrauer (2023)](https://ui.adsabs.harvard.edu/abs/2023AN....34430055M), [Christian et al. (2022)](https://ui.adsabs.harvard.edu/abs/2022AJ....163..207C): a second star moves with this one and shares its TESS pixel.
- TOI-2279.01, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TOI-2279.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-2279.01: false-positive probability 0.48 percent, nearby false-positive probability 0.00012 percent, on-target probability 0.9920, signal-to-noise 18.4 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-2279_TIC-115623434.json](TOI-2279_TIC-115623434.json).
- Public light-curve file list: [TOI-2279_TIC-115623434_light-curve-files.csv](TOI-2279_TIC-115623434_light-curve-files.csv).
- Folded light and transit tables: [TOI-2279.01_transit_folded_light.csv](TOI-2279.01_transit_folded_light.csv) (the numbers of the picture), [TOI-2279.01_folded-light.csv](TOI-2279.01_folded-light.csv), [TOI-2279.01_transits.csv](TOI-2279.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-2279, TIC 115623434, Gaia DR3 and DR4 1359544650277694720, 2MASS J17005896+4523103, WISE J170058.96+452310.8.
- Alternate spellings: TOI2279, TIC-115623434, TIC115623434.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
