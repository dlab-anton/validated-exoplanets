# TIC 154809195.01: a statistically validated planet, 2.2 Earth radii, 4.8362 days

> Updated on 2027-01-01: explained the difference from published odds.

TIC 154809195.01 is a statistically validated planet around TIC 154809195, 71 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 154809195.01 | 4.83619 | 2.22 | 5.9 % | 1 % | 0.75 % | validated |

![Folded light and single transits of TIC 154809195.01, period 4.83619 days](TIC-154809195.01_transit.svg)

## Who found it

- In the lists I searched, TIC 154809195.01 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user montalto on 2022-10-20.

A search of 46 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, GitHub, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28. AI readers also checked 5 earlier works for this signal, notably [github:jackrobling/planet-hunting](https://github.com/jackrobling/planet-hunting/blob/568ab06a3352071d0f81cb524133ef2c0df5b4cd/releases/v2026.12.27.1/runs/recovered-signals-20261227-r5/novelty.csv), [github:eumemic/exoplanets](https://github.com/eumemic/exoplanets/tree/e2eee928fd62), and found no prior validation.

## Why it passes as a planet

- Public TESS light curves show 52 repeating dips of TIC 154809195.01 every 4.83619 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.75 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Kunimoto et al. (2025, doi:10.3847/1538-3881/ae070a, Table 4) computed a chance of 0.0773 for TIC 154809195.01 with public TRICERATOPS; this result adds Gaia's limits on companions.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (5.9 %); Gaia's limits on unseen companions bring it down.

## Later comparison with published odds

- Kunimoto et al. (2025, TESS) gave TIC 154809195.01 a false-positive probability of 0.0773 (limit 0.015) from the same 52 transits. My public model alone also exceeds 0.015 (0.059); Gaia companion limits bring it to 0.00748.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-154809195.json](TIC-154809195.json).
- Public light-curve file list: [TIC-154809195_light-curve-files.csv](TIC-154809195_light-curve-files.csv).
- Folded light and transit tables: [TIC-154809195.01_transit_folded_light.csv](TIC-154809195.01_transit_folded_light.csv) (the numbers of the picture), [TIC-154809195.01_folded-light.csv](TIC-154809195.01_folded-light.csv), [TIC-154809195.01_transits.csv](TIC-154809195.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 154809195, Gaia DR3 and DR4 1148340187547257216, 2MASS J11421681+8625576, WISE J114214.60+862557.5, APASS 61159705.
- Alternate spellings: TIC-154809195, TIC154809195.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
