# TOI-7070.01: a statistically validated planet, 3.4 Earth radii, 4.4296 days (TIC 289218489)

TOI-7070.01 is a statistically validated planet around TOI-7070 (TIC 289218489), 194 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-7070.01 | 4.42963 | 3.40 | 2.4 % | 0.75 % | 0.36 % | validated |

![Folded light and single transits of TOI-7070.01, period 4.42963 days](TOI-7070.01_transit.svg)

## Who found it

- In the lists I searched, TOI-7070.01 was first listed by TESS project on 2024-10-24.

A search of 47 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28. AI readers also checked 14 earlier works for this signal, notably [zenodo:19660140](https://zenodo.org/records/19708949), [zenodo:25430915](https://zenodo.org/records/25430916), and found no prior validation.

## Why it passes as a planet

- Public TESS light curves show 10 repeating dips of TOI-7070.01 every 4.42963 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images rule out 32 of 35 nearby stars as the source of the dip. The false-positive probability counts the others.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.36 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.4 %); Gaia's limits on unseen companions bring it down.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-7070_TIC-289218489.json](TOI-7070_TIC-289218489.json).
- Public light-curve file list: [TOI-7070_TIC-289218489_light-curve-files.csv](TOI-7070_TIC-289218489_light-curve-files.csv).
- Folded light and transit tables: [TOI-7070.01_transit_folded_light.csv](TOI-7070.01_transit_folded_light.csv) (the numbers of the picture), [TOI-7070.01_folded-light.csv](TOI-7070.01_folded-light.csv), [TOI-7070.01_transits.csv](TOI-7070.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-7070, TIC 289218489, Gaia DR3 and DR4 1765173593779706752, 2MASS J20592197+1804188, WISE J205921.98+180418.5.
- Alternate spellings: TOI7070, TIC-289218489, TIC289218489.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
