# TIC 50099421.92: a statistically validated planet, 2.0 Earth radii, 12.2619 days

> Updated on 2026-12-31: corrected who listed the signal first.

TIC 50099421.92 is a statistically validated planet around TIC 50099421, 67 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 50099421.92 | 12.26194 | 1.97 | 5.7 % | 0.68 % | 0.51 % | validated |

![Folded light and single transits of TIC 50099421.92, period 12.26194 days](TIC-50099421.92_transit.svg)

## Who found it

- In the lists I searched, TIC 50099421.92 was first listed by AClaybrook/tess-planet-candidates on GitHub on 2026-12-13.

A search of 50 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 7 repeating dips of TIC 50099421.92 every 12.26194 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.51 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (5.7 % and 2.8 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TIC 50099421.92, [Claybrook (2026)](https://zenodo.org/records/25648885): the odds of a false alarm came out above the limit.
- TIC 50099421.92, [Ibrahim (2026)](https://zenodo.org/records/23569126): more than one source lies within 10 arcseconds, with simulated bound companions surviving.
- TIC 50099421.92, [Barve (2026)](https://zenodo.org/records/23957985): the star's measured sky position shows excess scatter at significance 14.70.
- TIC 50099421.92, [Claybrook (2026)](https://zenodo.org/records/25737370): their study put the false-positive chance at 17 per cent in one test.
- What I measure for TIC 50099421.92: false-positive probability 0.51 percent, nearby false-positive probability 0 percent, on-target probability 0.9988, signal-to-noise 8.6 sigma (`fpp_92.json`). All rules hold, also those for the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-50099421.json](TIC-50099421.json).
- Public light-curve file list: [TIC-50099421_light-curve-files.csv](TIC-50099421_light-curve-files.csv).
- Folded light and transit tables: [TIC-50099421.92_transit_folded_light.csv](TIC-50099421.92_transit_folded_light.csv) (the numbers of the picture), [TIC-50099421.92_folded-light.csv](TIC-50099421.92_folded-light.csv), [TIC-50099421.92_transits.csv](TIC-50099421.92_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 50099421, Gaia DR3 and DR4 3028405599610871680, 2MASS J07275976-1555570, WISE J072759.69-155556.8, APASS 7961994.
- Alternate spellings: TIC-50099421, TIC50099421.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
