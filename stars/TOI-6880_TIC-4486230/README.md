# TOI-6880.01: a statistically validated planet, 2.1 Earth radii, 14.9166 days (TIC 4486230)

> Updated on 2026-12-30: added earlier doubt notes and measurements for TOI-6880.01.

TOI-6880.01 is a statistically validated planet around TOI-6880 (TIC 4486230), 116 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-6880.01 | 14.91664 | 2.10 | 4.6 % | 1.2 % | 0.61 % | validated |

![Folded light and single transits of TOI-6880.01, period 14.91664 days](TOI-6880.01_transit.svg)

## Who found it

- In the lists I searched, TOI-6880.01 was first listed by TESS project on 2024-01-25.

A search of 49 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28. AI readers also checked 17 earlier works for this signal, notably [github:mariyaholic/ad_astra](https://github.com/mariyaholic/ad_astra/blob/f22b96861b596d63ea79453c6cdeea85bc05b2b2/reports/handback-cloud-2d4fc21465917a09/REPORT.md), [zenodo:25430915](https://zenodo.org/records/25430916), and found no prior validation.

## Why it passes as a planet

- Public TESS light curves show 9 repeating dips of TOI-6880.01 every 14.91664 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.61 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (4.6 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- For TOI-6880.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io) noted: from the folded light alone, other causes came out above the limit. I measure false-positive probability 0.61 percent and nearby false-positive probability 0 percent, with pixel images and Gaia data added.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-6880_TIC-4486230.json](TOI-6880_TIC-4486230.json).
- Public light-curve file list: [TOI-6880_TIC-4486230_light-curve-files.csv](TOI-6880_TIC-4486230_light-curve-files.csv).
- Folded light and transit tables: [TOI-6880.01_transit_folded_light.csv](TOI-6880.01_transit_folded_light.csv) (the numbers of the picture), [TOI-6880.01_folded-light.csv](TOI-6880.01_folded-light.csv), [TOI-6880.01_transits.csv](TOI-6880.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-6880, TIC 4486230, Gaia DR3 and DR4 879008973169515008, 2MASS J07481686+3011056, WISE J074816.93+301104.4.
- Alternate spellings: TOI6880, TIC-4486230, TIC4486230.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
