# TOI-5697.01: a statistically validated planet, 2.3 Earth radii, 6.2183 days (TIC 416739490)

TOI-5697.01 is a statistically validated planet around TOI-5697 (TIC 416739490), 150 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-5697.01 | 6.21831 | 2.31 | 2.9 % | 0.88 % | 0.45 % | validated |

![Folded light and single transits of TOI-5697.01, period 6.21831 days](TOI-5697.01_transit.svg)

## Who found it

- In the lists I searched, TOI-5697.01 was first listed by TESS project on 2022-07-28.

A search of 50 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, DataCite, Semantic Scholar, DACE and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 24 repeating dips of TOI-5697.01 every 6.21831 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.45 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.9 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-5697.01, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/): the signal is weak.
- TOI-5697.01, [Collier and Derfer (2026)](https://auto-fpp.com/): odd and even transits seemed unequally deep.
- TOI-5697.01, [Claybrook (2026)](https://zenodo.org/records/25648885): a question from the Gaia data or the light curve stays open.
- TOI-5697.01, [Claybrook (2026)](https://zenodo.org/records/25648885): the shape of the star in the Gaia images hints at a second star.
- TOI-5697.01, [Berger et al. (2026)](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=J/AJ/171/23): the star is larger than listed, and the size of the planet is very uncertain.
- TOI-5697.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-5697.01: false-positive probability 0.45 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 11.9 sigma (`fpp_01.json`). All rules hold, also those for odd and even transits, the source of the light, the strength of the signal and the shape of the transit.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-5697_TIC-416739490.json](TOI-5697_TIC-416739490.json).
- Public light-curve file list: [TOI-5697_TIC-416739490_light-curve-files.csv](TOI-5697_TIC-416739490_light-curve-files.csv).
- Folded light and transit tables: [TOI-5697.01_transit_folded_light.csv](TOI-5697.01_transit_folded_light.csv) (the numbers of the picture), [TOI-5697.01_folded-light.csv](TOI-5697.01_folded-light.csv), [TOI-5697.01_transits.csv](TOI-5697.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-5697, TIC 416739490, Gaia DR3 and DR4 13173974662864256, 2MASS J03353773+1050346, WISE J033537.72+105034.5.
- Alternate spellings: TOI5697, TIC-416739490, TIC416739490.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
