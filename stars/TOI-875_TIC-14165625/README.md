# TOI-875.01: a statistically validated planet, 2.5 Earth radii, 11.0151 days (TIC 14165625)

> Updated on 2026-12-31: named refereed odds from published vetting tables.

TOI-875.01 is a statistically validated planet around TOI-875 (TIC 14165625), 106 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-875.01 | 11.01510 | 2.46 | 1.3 % | 0.31 % | 0.16 % | validated |

![Folded light and single transits of TOI-875.01, period 11.01510 days](TOI-875.01_transit.svg)

## Who found it

- In the lists I searched, TOI-875.01 was first listed by TESS project on 2019-07-12.

A search of 48 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, DataCite, Semantic Scholar, ESO and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 12 repeating dips of TOI-875.01 every 11.01510 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.16 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- Giacalone et al. (January 2021, TESS sectors 1 to 26) gave TOI-875.01 a false-positive probability of 0.04 (limit 0.015) and a nearby one of 0.00107 (limit 0.001). I use 3 newer TESS sectors (4 to 12 transits, signal-to-noise ratio 11.5 to 13.5), pixel images excluding 8 neighbours, and Gaia companion limits.
- TOI-875.01, [lost-transits](https://zenodo.org/records/25645510): the transit times are uneven, failing a straight-line test with p-value 0.00018.
- TOI-875.01, [lost-transits](https://zenodo.org/records/25645510): their straight-line timing test fails with a p-value of 0.00018.
- TOI-875.01, [lost-transits](https://zenodo.org/records/25645510): their summary flags uneven transit times and says to review it first.
- TOI-875.01, [Cacciapuoti et al. (2022)](https://ui.adsabs.harvard.edu/abs/2022MNRAS.513..102C): in sector 5, changing starlight causes an unusual event.
- What I measure for TOI-875.01: false-positive probability 0.16 percent, nearby false-positive probability 0 percent, on-target probability 0.9999, signal-to-noise 13.5 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the strength of the signal.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-875_TIC-14165625.json](TOI-875_TIC-14165625.json).
- Public light-curve file list: [TOI-875_TIC-14165625_light-curve-files.csv](TOI-875_TIC-14165625_light-curve-files.csv).
- Folded light and transit tables: [TOI-875.01_transit_folded_light.csv](TOI-875.01_transit_folded_light.csv) (the numbers of the picture), [TOI-875.01_folded-light.csv](TOI-875.01_folded-light.csv), [TOI-875.01_transits.csv](TOI-875.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-875, TIC 14165625, Gaia DR3 and DR4 4820828591913853696, 2MASS J05120890-3742313, WISE J051208.92-374230.8.
- Alternate spellings: TOI875, TIC-14165625, TIC14165625.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
