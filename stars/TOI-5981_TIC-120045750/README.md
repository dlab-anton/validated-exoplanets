# TOI-5981.01: a statistically validated planet, 2.4 Earth radii, 7.0142 days (TIC 120045750)

> Updated on 2026-12-31: wrote down that the star is listed in a wide pair.

> Updated on 2027-01-01: explained the difference from published odds.

TOI-5981.01 is a statistically validated planet around TOI-5981 (KIC 3932730, TIC 120045750), 71 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-5981.01 | 7.01425 | 2.35 | 2.8 % | 0.5 % | 0.41 % | validated |

![Folded light and single transits of TOI-5981.01, period 7.01425 days](TOI-5981.01_transit.svg)

## Who found it

- In the lists I searched, TOI-5981.01 was first listed by TESS project on 2022-12-01.

A search of 51 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, ESO, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28.

## Why it passes as a planet

- Public TESS light curves show 30 repeating dips of TOI-5981.01 every 7.01425 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.41 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.8 % and 0.11 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-5981.01, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/): the centre of the light moves in one of three sectors.
- TOI-5981.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- TOI-5981.01, [El-Badry et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021MNRAS.506.2269E): another star 30 arcseconds away moves with this one.
- What I measure for TOI-5981.01: false-positive probability 0.41 percent, nearby false-positive probability 0 percent, on-target probability 0.9925, signal-to-noise 19.0 sigma (`fpp_01.json`). All rules hold, also those for the source of the light.

## Later comparison with published odds

- Kunimoto et al. (2025, TESS) gave TOI-5981.01 a false-positive probability of 0.0277 (limit 0.015) and a nearby one of 0.0014 (limit 0.001) from the same 30 transits. My public model alone also exceeds 0.015 (0.0282); Gaia companion limits bring it to 0.00408.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-5981_TIC-120045750.json](TOI-5981_TIC-120045750.json).
- Public light-curve file list: [TOI-5981_TIC-120045750_light-curve-files.csv](TOI-5981_TIC-120045750_light-curve-files.csv).
- Folded light and transit tables: [TOI-5981.01_transit_folded_light.csv](TOI-5981.01_transit_folded_light.csv) (the numbers of the picture), [TOI-5981.01_folded-light.csv](TOI-5981.01_folded-light.csv), [TOI-5981.01_transits.csv](TOI-5981.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-5981, KIC 3932730, TIC 120045750, Gaia DR3 and DR4 2103202092801113472, 2MASS J18555236+3903419.
- Alternate spellings: TOI5981, KIC-3932730, KIC3932730, TIC-120045750, TIC120045750.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
