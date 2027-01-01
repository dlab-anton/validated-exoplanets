# TIC 193718989.91: a statistically validated planet, 2.5 Earth radii, 24.5329 days

> Updated on 2026-12-31: corrected who listed the signal first.

TIC 193718989.91 is a statistically validated planet around TIC 193718989, 85 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 193718989.91 | 24.53289 | 2.54 | 2.6 % | 0.55 % | 0.36 % | validated |

![Folded light and single transits of TIC 193718989.91, period 24.53289 days](TIC-193718989.91_transit.svg)

## Who found it

- In the lists I searched, TIC 193718989.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-08.

A search of 49 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 8 repeating dips of TIC 193718989.91 every 24.53289 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.36 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.6 %); Gaia's limits on unseen companions bring it down.
- One external automated catalogue flagged a signal here as doubtful without settling it.

## What others doubted, and what I found

- TIC 193718989.91, [Claybrook (2026)](https://zenodo.org/records/25648885), [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the odds of a false alarm came out above the limit.
- TIC 193718989.91, [Zenodo record 25375754](https://zenodo.org/records/25375754): in sector 25 their list flags the star as variable with no valid period.
- TIC 193718989.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): a neighbouring star is close enough to be the source of the dip.
- TIC 193718989.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their new signal-to-noise fell to 0 from 11.07.
- TIC 193718989.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their sector 52 light-centre row shows a large value, 96.477, with no units.
- TIC 193718989.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their sector 80 light-centre row shows a large value, 45.29, with no units.
- TIC 193718989.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their light-centre table notes a neighbouring star 10.0 arcseconds away, without units.
- TIC 193718989.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): another summary row notes a neighbouring star 10.0 arcseconds away, without column units.
- TIC 193718989.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their sector 79 light-centre row shows a large value, 81.802, with no units.
- What I measure for TIC 193718989.91: false-positive probability 0.36 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 11.1 sigma (`fpp_91.json`). All rules hold, also those for the source of the light, the strength of the signal, the period and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-193718989.json](TIC-193718989.json).
- Public light-curve file list: [TIC-193718989_light-curve-files.csv](TIC-193718989_light-curve-files.csv).
- Folded light and transit tables: [TIC-193718989.91_transit_folded_light.csv](TIC-193718989.91_transit_folded_light.csv) (the numbers of the picture), [TIC-193718989.91_folded-light.csv](TIC-193718989.91_folded-light.csv), [TIC-193718989.91_transits.csv](TIC-193718989.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 193718989, Gaia DR3 and DR4 1346023547769345792, 2MASS J17501306+4206347, WISE J175013.04+420634.2, APASS 51666690.
- Alternate spellings: TIC-193718989, TIC193718989.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
