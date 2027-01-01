# TOI-5423.02: a statistically validated planet, 3.4 Earth radii, 3.3932 days (TIC 47319867)

> Updated on 2026-12-30: added earlier doubt notes and measurements for TOI-5423.02.

TOI-5423.02 is a statistically validated planet around TOI-5423 (TIC 47319867), 258 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-5423.02 | 3.39319 | 3.39 | 1.4 % | 0.39 % | 0.24 % | validated |

![Folded light and single transits of TOI-5423.02, period 3.39319 days](TOI-5423.02_transit.svg)

## Who found it

- In the lists I searched, TOI-5423.02 was first listed by TESS project on 2025-01-09.

A search of 49 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28. AI readers also checked 19 earlier works for this signal, notably [zenodo:24571361](https://zenodo.org/records/24571362), [zenodo:25446285](https://zenodo.org/records/25446286), and found no prior validation.

## Why it passes as a planet

- Public TESS light curves show 22 repeating dips of TOI-5423.02 every 3.39319 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.24 percent. All 22 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (0.41 % for a neighbouring star); pixel images that exclude neighbouring stars bring it down.

## What others doubted, and what I found

- For TOI-5423.02, [zenodo:25645509](https://zenodo.org/records/25645510) (2026-12-26) noted: the period is ambiguous. I measure a chance of 0.18 percent that the period is another one (`verdict.json`). This answers it.
- For TOI-5423.02, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io) noted: from the folded light alone, other causes came out above the limit. I measure false-positive probability 0.24 percent and nearby false-positive probability 0 percent, with pixel images and Gaia data added.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-5423_TIC-47319867.json](TOI-5423_TIC-47319867.json).
- Public light-curve file list: [TOI-5423_TIC-47319867_light-curve-files.csv](TOI-5423_TIC-47319867_light-curve-files.csv).
- Folded light and transit tables: [TOI-5423.02_transit_folded_light.csv](TOI-5423.02_transit_folded_light.csv) (the numbers of the picture), [TOI-5423.02_folded-light.csv](TOI-5423.02_folded-light.csv), [TOI-5423.02_transits.csv](TOI-5423.02_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-5423, TIC 47319867, Gaia DR3 and DR4 3366630632031087360, 2MASS J07121826+2045072, WISE J071218.26+204507.0.
- Alternate spellings: TOI5423, TIC-47319867, TIC47319867.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
