# TOI-7459.01: a statistically validated planet, 2.1 Earth radii, 8.9511 days (TIC 417829948)

> Updated on 2027-01-01: corrected who first listed the signal.

TOI-7459.01 is a statistically validated planet around TOI-7459 (TIC 417829948), 111 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-7459.01 | 8.95111 | 2.09 | 3.7 % | 0.92 % | 0.51 % | validated |

![Folded light and single transits of TOI-7459.01, period 8.95111 days](TOI-7459.01_transit.svg)

## Who found it

- In the lists I searched, TOI-7459.01 was first listed by Valizadegan and co-authors on 2025-02-13 (UTC); newly validated here. Also listed by TESS project, 2025-06-05 (UTC); Martinho and Valizadegan in Zenodo record 17707413, 2025-12-10 (UTC). The TESS mission's own signal search detected the signal too.

A search of 48 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, DataCite, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 8 repeating dips of TOI-7459.01 every 8.95111 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.51 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (3.7 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-7459.01, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/): the signal is weak.
- TOI-7459.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-7459.01: false-positive probability 0.51 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 10.1 sigma (`fpp_01.json`). All rules hold, also those for the strength of the signal.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-7459_TIC-417829948.json](TOI-7459_TIC-417829948.json).
- Public light-curve file list: [TOI-7459_TIC-417829948_light-curve-files.csv](TOI-7459_TIC-417829948_light-curve-files.csv).
- Folded light and transit tables: [TOI-7459.01_transit_folded_light.csv](TOI-7459.01_transit_folded_light.csv) (the numbers of the picture), [TOI-7459.01_folded-light.csv](TOI-7459.01_folded-light.csv), [TOI-7459.01_transits.csv](TOI-7459.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-7459, TIC 417829948, Gaia DR3 and DR4 1068494439116192000, 2MASS J09121443+6520498, WISE J091214.36+652049.9.
- Alternate spellings: TOI7459, TIC-417829948, TIC417829948.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: corrected who first listed the signal; said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
