# TOI-7570.01: a statistically validated planet, 3.6 Earth radii, 11.8106 days (TIC 172463434)

> Updated on 2026-12-30: added earlier doubt notes and measurements for TOI-7570.01.

TOI-7570.01 is a statistically validated planet around TOI-7570 (TIC 172463434), 233 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-7570.01 | 11.81063 | 3.62 | 5.9 % | 0.71 % | 0.47 % | validated |

![Folded light and single transits of TOI-7570.01, period 11.81063 days](TOI-7570.01_transit.svg)

## Who found it

- In the lists I searched, TOI-7570.01 was first listed by TESS project on 2025-10-30.

A search of 47 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28. AI readers also checked 17 earlier works for this signal, notably [zenodo:25446285](https://zenodo.org/records/25446286), [github:mariyaholic/ad_astra](https://github.com/mariyaholic/ad_astra/blob/f22b96861b596d63ea79453c6cdeea85bc05b2b2/reports/handback-cloud-9fd89d5afcbbf763/REPORT.md), and found no prior validation.

## Why it passes as a planet

- Public TESS light curves show 7 repeating dips of TOI-7570.01 every 11.81063 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.47 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (5.9 % and 4.4 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- For TOI-7570.01, [TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286) (2026-12-20) noted: low score for this star as the source, from two sectors. I measure on-target probability 0.9996, nearby false-positive probability 0 (`planet_01.json; fpp_01.json; blind_r2_pixels.json`). This answers it.
- For TOI-7570.01, [github:mariyaholic/ad_astra](https://github.com/mariyaholic/ad_astra/blob/f22b96861b596d63ea79453c6cdeea85bc05b2b2/reports/handback-cloud-9fd89d5afcbbf763/REPORT.md) noted: their count of possible blended stars was inconclusive. I measure on-target probability 0.9996, nearby false-positive probability 0 (`planet_01.json`). This answers it.
- For TOI-7570.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io) noted: from the folded light alone, other causes came out above the limit. I measure false-positive probability 0.47 percent and nearby false-positive probability 0 percent, with pixel images and Gaia data added.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-7570_TIC-172463434.json](TOI-7570_TIC-172463434.json).
- Public light-curve file list: [TOI-7570_TIC-172463434_light-curve-files.csv](TOI-7570_TIC-172463434_light-curve-files.csv).
- Folded light and transit tables: [TOI-7570.01_transit_folded_light.csv](TOI-7570.01_transit_folded_light.csv) (the numbers of the picture), [TOI-7570.01_folded-light.csv](TOI-7570.01_folded-light.csv), [TOI-7570.01_transits.csv](TOI-7570.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-7570, TIC 172463434, Gaia DR3 and DR4 2918714436968050176, 2MASS J06404911-2827193, WISE J064049.11-282719.5.
- Alternate spellings: TOI7570, TIC-172463434, TIC172463434.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
