# TOI-7851.01: a statistically validated planet, 3.8 Earth radii, 11.0074 days (TIC 73232401)

> Updated on 2026-12-30: corrected who first listed the signal.

TOI-7851.01 is a statistically validated planet around TOI-7851 (TIC 73232401), 132 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-7851.01 | 11.00743 | 3.75 | 1.7 % | 0.47 % | 0.25 % | validated |

![Folded light and single transits of TOI-7851.01, period 11.00743 days](TOI-7851.01_transit.svg)

## Who found it

- In the lists I searched, TOI-7851.01 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user salinas on 2025-03-21.

A search of 45 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 8 repeating dips of TOI-7851.01 every 11.00743 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.25 percent. All 22 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Without the pixel-image check, TOI-7851.01 still has a false-positive probability of 0.21 percent and passes validation.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (1.7 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-7851.01, [Lafarga et al. (2026)](https://zenodo.org/records/19661443): a chance of about a quarter that the light is lost on a nearby star.
- TOI-7851.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): a neighbouring star is close enough to be the source of the dip.
- TOI-7851.01, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/): smoothing of the light at the end of a sector may have spoiled the shape.
- TOI-7851.01, [The catalogue of the fast box search](https://zenodo.org/records/24093964), [tess-open-tois](https://github.com/nrolabs/tess-open-tois): the centre of the light seemed to move away from the star.
- TOI-7851.01, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): few transits are whole, and many lie near gaps in the data.
- What I measure for TOI-7851.01: false-positive probability 0.25 percent, nearby false-positive probability 4.3e-28 percent, on-target probability 0.9999, signal-to-noise 32.6 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the shape of the transit.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-7851_TIC-73232401.json](TOI-7851_TIC-73232401.json).
- Public light-curve file list: [TOI-7851_TIC-73232401_light-curve-files.csv](TOI-7851_TIC-73232401_light-curve-files.csv).
- Folded light and transit tables: [TOI-7851.01_transit_folded_light.csv](TOI-7851.01_transit_folded_light.csv) (the numbers of the picture), [TOI-7851.01_folded-light.csv](TOI-7851.01_folded-light.csv), [TOI-7851.01_transits.csv](TOI-7851.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-7851, TIC 73232401, Gaia DR3 and DR4 6133767280751815808, 2MASS J12405855-4311232, WISE J124058.51-431123.7.
- Alternate spellings: TOI7851, TIC-73232401, TIC73232401.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
