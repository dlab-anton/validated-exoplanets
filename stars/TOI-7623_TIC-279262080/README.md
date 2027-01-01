# TOI-7623.01: a statistically validated planet, 2.9 Earth radii, 4.3509 days (TIC 279262080)

TOI-7623.01 is a statistically validated planet around TOI-7623 (TIC 279262080), 178 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-7623.01 | 4.35087 | 2.89 | 0.21 % | 0.063 % | 0.039 % | validated |

![Folded light and single transits of TOI-7623.01, period 4.35087 days](TOI-7623.01_transit.svg)

## Who found it

- In the lists I searched, TOI-7623.01 was first listed by TESS project on 2026-01-15.

A search of 49 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 44 repeating dips of TOI-7623.01 every 4.35087 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images rule out 61 of 63 nearby stars as the source of the dip. The false-positive probability counts the others.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.039 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- TOI-7623.01, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/): the shape of the dip is slightly uneven, and a flare spoils one transit.
- TOI-7623.01, [Machine-learned rankings of open TESS candidates](https://zenodo.org/records/25532749): the score for a planet is low or unsure.
- TOI-7623.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): a neighbouring star is close enough to be the source of the dip.
- TOI-7623.01, [Semedo (2026)](https://zenodo.org/records/25430916): the star is brighter than its colour suggests, as two equal stars would be.
- What I measure for TOI-7623.01: false-positive probability 0.039 percent, nearby false-positive probability 1e-23 percent, on-target probability 0.9242, signal-to-noise 20.0 sigma (`fpp_01.json`). All rules hold, also those for the source of the light, the strength of the signal, the odds and the shape of the transit.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-7623_TIC-279262080.json](TOI-7623_TIC-279262080.json).
- Public light-curve file list: [TOI-7623_TIC-279262080_light-curve-files.csv](TOI-7623_TIC-279262080_light-curve-files.csv).
- Folded light and transit tables: [TOI-7623.01_transit_folded_light.csv](TOI-7623.01_transit_folded_light.csv) (the numbers of the picture), [TOI-7623.01_folded-light.csv](TOI-7623.01_folded-light.csv), [TOI-7623.01_transits.csv](TOI-7623.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-7623, TIC 279262080, Gaia DR3 and DR4 520110373363528832, 2MASS J01431694+6842505, WISE J014316.90+684250.4.
- Alternate spellings: TOI7623, TIC-279262080, TIC279262080.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
