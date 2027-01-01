# TOI-1887.01: a statistically validated planet, 2.6 Earth radii, 2.2001 days (TIC 229586455)

TOI-1887.01 is a statistically validated planet around TOI-1887 (TIC 229586455), 138 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-1887.01 | 2.20014 | 2.60 | 3.2 % | 0.92 % | 0.46 % | validated |

![Folded light and single transits of TOI-1887.01, period 2.20014 days](TOI-1887.01_transit.svg)

## Who found it

- In the lists I searched, TOI-1887.01 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user kruse on 2020-04-01.

A search of 47 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, SOPHIE, ELODIE and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 409 repeating dips of TOI-1887.01 every 2.20014 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.46 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (3.2 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-1887.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-1887.01: false-positive probability 0.46 percent, nearby false-positive probability 0 percent, on-target probability 0.9978, signal-to-noise 45.1 sigma (`fpp_01.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-1887_TIC-229586455.json](TOI-1887_TIC-229586455.json).
- Public light-curve file list: [TOI-1887_TIC-229586455_light-curve-files.csv](TOI-1887_TIC-229586455_light-curve-files.csv).
- Folded light and transit tables: [TOI-1887.01_transit_folded_light.csv](TOI-1887.01_transit_folded_light.csv) (the numbers of the picture), [TOI-1887.01_folded-light.csv](TOI-1887.01_folded-light.csv), [TOI-1887.01_transits.csv](TOI-1887.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-1887, TIC 229586455, Gaia DR3 and DR4 2269045795302848128, 2MASS J18052859+7508428, WISE J180528.48+750843.7.
- Alternate spellings: TOI1887, TIC-229586455, TIC229586455.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
