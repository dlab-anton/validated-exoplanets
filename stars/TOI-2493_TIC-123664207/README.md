# TOI-2493.01: a statistically validated planet, 2.6 Earth radii, 79.0302 days (TIC 123664207)

TOI-2493.01 is a statistically validated planet around TOI-2493 (TIC 123664207), 93 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-2493.01 | 79.03020 | 2.64 | 0.69 % | 0.14 % | 0.073 % | validated |

![Folded light and single transits of TOI-2493.01, period 79.03020 days](TOI-2493.01_transit.svg)

## Who found it

- In the lists I searched, TOI-2493.01 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user steuer on 2021-02-15.

A search of 48 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, ESO, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28.

## Why it passes as a planet

- Public TESS light curves show 3 repeating dips of TOI-2493.01 every 79.03020 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.073 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- TOI-2493.01, [Machine-learned rankings of open TESS candidates](https://zenodo.org/records/25532749): the score for a planet is low or unsure.
- TOI-2493.01, [theosteige/astra-exoplanets](https://github.com/theosteige/astra-exoplanets): four extreme measurements outside the dip made their first test inconclusive.
- TOI-2493.01, [New TESS transits of published long-period candidates](https://zenodo.org/records/25569102): their search of 5 new sectors logged no triggers.
- What I measure for TOI-2493.01: false-positive probability 0.073 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 12.8 sigma (`fpp_01.json`). All rules hold, also those for the strength of the signal and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-2493_TIC-123664207.json](TOI-2493_TIC-123664207.json).
- Public light-curve file list: [TOI-2493_TIC-123664207_light-curve-files.csv](TOI-2493_TIC-123664207_light-curve-files.csv).
- Folded light and transit tables: [TOI-2493.01_transit_folded_light.csv](TOI-2493.01_transit_folded_light.csv) (the numbers of the picture), [TOI-2493.01_folded-light.csv](TOI-2493.01_folded-light.csv), [TOI-2493.01_transits.csv](TOI-2493.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-2493, TIC 123664207, Gaia DR3 and DR4 2917842382508546560, 2MASS J05585906-2134321, WISE J055859.08-213430.8.
- Alternate spellings: TOI2493, TIC-123664207, TIC123664207.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
