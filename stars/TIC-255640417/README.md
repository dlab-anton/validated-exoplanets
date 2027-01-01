# TIC 255640417.91: a statistically validated planet, 2.6 Earth radii, 6.8837 days

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2026-12-31: wrote down that the star is listed in a wide pair.

TIC 255640417.91 is a statistically validated planet around TIC 255640417, 181 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 255640417.91 | 6.88370 | 2.63 | 2 % | 0.74 % | 0.39 % | validated |

![Folded light and single transits of TIC 255640417.91, period 6.88370 days](TIC-255640417.91_transit.svg)

## Who found it

- In the lists I searched, TIC 255640417.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.

A search of 46 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 45 repeating dips of TIC 255640417.91 every 6.88370 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images rule out 12 of 13 nearby stars as the source of the dip. The false-positive probability counts the other one.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.39 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TIC 255640417.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): a neighbouring star is close enough to be the source of the dip.
- TIC 255640417.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 255640417.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): one predicted transit had a negative depth of -238.1 parts per million.
- TIC 255640417.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): another predicted transit had a near-zero depth of 40 parts per million.
- TIC 255640417.91, [El-Badry et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021MNRAS.506.2269E): a second star moves with this one and shares its TESS pixel.
- TIC 255640417.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in the light taken every two minutes the signal is weak.
- TIC 255640417.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the signal is weak, and the centre of the light lies a few arcseconds away.
- What I measure for TIC 255640417.91: false-positive probability 0.39 percent, nearby false-positive probability 0.0026 percent, on-target probability 0.9452, signal-to-noise 17.4 sigma (`fpp_91.json`). All rules hold, also those for the source of the light and the strength of the signal.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-255640417.json](TIC-255640417.json).
- Public light-curve file list: [TIC-255640417_light-curve-files.csv](TIC-255640417_light-curve-files.csv).
- Folded light and transit tables: [TIC-255640417.91_transit_folded_light.csv](TIC-255640417.91_transit_folded_light.csv) (the numbers of the picture), [TIC-255640417.91_folded-light.csv](TIC-255640417.91_folded-light.csv), [TIC-255640417.91_transits.csv](TIC-255640417.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 255640417, Gaia DR3 and DR4 5502385652057715456, 2MASS J06325894-5145193, WISE J063258.93-514519.4, APASS 25549545.
- Alternate spellings: TIC-255640417, TIC255640417.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
