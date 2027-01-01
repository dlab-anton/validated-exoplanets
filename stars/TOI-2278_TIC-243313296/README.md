# TOI-2278.01: a statistically validated planet, 1.0 Earth radii, 1.4663 days (TIC 243313296)

> Updated on 2026-12-30: added earlier doubt notes and measurements for TOI-2278.01.

> Updated on 2026-12-31: noted uncounted listed companion from adaptive-optics report.

TOI-2278.01 is a statistically validated planet around TOI-2278 (TIC 243313296), 44 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-2278.01 | 1.46634 | 1.04 | 8.1 % | 1.2 % | 0.99 % | validated |

![Folded light and single transits of TOI-2278.01, period 1.46634 days](TOI-2278.01_transit.svg)

## Who found it

- In the lists I searched, TOI-2278.01 was first listed by TESS project on 2020-09-30.

A search of 45 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar, GitHub, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28. AI readers also checked 17 earlier works for this signal, notably [zenodo:18355194](https://zenodo.org/records/18355195), [zenodo:25446285](https://zenodo.org/records/25446286), and found no prior validation.

## Why it passes as a planet

- Public TESS light curves show 386 repeating dips of TOI-2278.01 every 1.46634 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.99 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (8.1 %); Gaia's limits on unseen companions bring it down.
- ShARCS lists a star at 9.4 arcsec. I identify it with TIC 243313300, which was already in the odds and excluded by the pixels. If it were a second star, nearby false-positive probability (NFPP) would be 0.011 and the validation would not hold.

## What others doubted, and what I found

- For TOI-2278.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io) noted: from the folded light alone, other causes came out above the limit. I measure false-positive probability 0.99 percent and nearby false-positive probability 0 percent, with pixel images and Gaia data added.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-2278_TIC-243313296.json](TOI-2278_TIC-243313296.json).
- Public light-curve file list: [TOI-2278_TIC-243313296_light-curve-files.csv](TOI-2278_TIC-243313296_light-curve-files.csv).
- Folded light and transit tables: [TOI-2278.01_transit_folded_light.csv](TOI-2278.01_transit_folded_light.csv) (the numbers of the picture), [TOI-2278.01_folded-light.csv](TOI-2278.01_folded-light.csv), [TOI-2278.01_transits.csv](TOI-2278.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-2278, TIC 243313296, Gaia DR3 and DR4 2142601408353793408, 2MASS J19180305+5614097, WISE J191803.14+561411.6.
- Alternate spellings: TOI2278, TIC-243313296, TIC243313296.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
