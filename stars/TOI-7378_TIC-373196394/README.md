# TOI-7378.01: a statistically validated planet, 2.0 Earth radii, 7.0814 days (TIC 373196394)

> Updated on 2026-12-30: added earlier doubt notes and measurements for TOI-7378.01.

TOI-7378.01 is a statistically validated planet around TOI-7378 (TIC 373196394), 60 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-7378.01 | 7.08144 | 1.98 | 7.7 % | 1.4 % | 1 % | validated |

![Folded light and single transits of TOI-7378.01, period 7.08144 days](TOI-7378.01_transit.svg)

## Who found it

- In the lists I searched, TOI-7378.01 was first listed by TESS project on 2025-04-10.

A search of 47 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28. AI readers also checked 17 earlier works for this signal, notably [zenodo:25446285](https://zenodo.org/records/25446286), [github:mariyaholic/ad_astra](https://github.com/mariyaholic/ad_astra/blob/f22b96861b596d63ea79453c6cdeea85bc05b2b2/reports/handback-cloud-b548f0b5b1bf110a/REPORT.md), and found no prior validation.

## Why it passes as a planet

- Public TESS light curves show 22 repeating dips of TOI-7378.01 every 7.08144 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images rule out 77 of 81 nearby stars as the source of the dip. The false-positive probability counts the others.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (7.7 % and 0.24 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- For TOI-7378.01, [github:mariyaholic/ad_astra](https://github.com/mariyaholic/ad_astra/blob/f22b96861b596d63ea79453c6cdeea85bc05b2b2/reports/handback-cloud-b548f0b5b1bf110a/REPORT.md) noted: their count of possible blended stars was inconclusive. I measure on-target probability 0.9681, nearby false-positive probability 4e-07 (`planet_01.json`). This answers it.
- For TOI-7378.01, [github:eumemic/exoplanets](https://github.com/eumemic/exoplanets/tree/e2eee928fd62) (2026-11-04) noted: a neighbour close enough to matter, 9.06 arcsec away. I measure on-target probability 0.9681, nearby false-positive probability 4e-07 (`planet_01.json`). This answers it.
- For TOI-7378.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io) noted: from the folded light alone, other causes came out above the limit. I measure false-positive probability 1 percent and nearby false-positive probability 4e-05 percent, with pixel images and Gaia data added.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-7378_TIC-373196394.json](TOI-7378_TIC-373196394.json).
- Public light-curve file list: [TOI-7378_TIC-373196394_light-curve-files.csv](TOI-7378_TIC-373196394_light-curve-files.csv).
- Folded light and transit tables: [TOI-7378.01_transit_folded_light.csv](TOI-7378.01_transit_folded_light.csv) (the numbers of the picture), [TOI-7378.01_folded-light.csv](TOI-7378.01_folded-light.csv), [TOI-7378.01_transits.csv](TOI-7378.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-7378, TIC 373196394, Gaia DR3 and DR4 1867577987926212096, 2MASS J21193704+3606161, WISE J211937.01+360614.9.
- Alternate spellings: TOI7378, TIC-373196394, TIC373196394.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
