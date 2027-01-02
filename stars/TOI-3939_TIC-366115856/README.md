# TOI-3939.01: a statistically validated planet, 11.0 Earth radii, 2.3466 days (TIC 366115856)

TOI-3939.01 is a statistically validated planet around TOI-3939 (TIC 366115856), 260 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-3939.01 | 2.34665 | 10.96 | 0.029 % | 0.011 % | 0.02 % | validated |

I use Gaia Data Release 4 (DR4) and the International Astronomical Union (IAU) boundary.

TOI-3939.01 has 10.96 Earth radii. From 8 Earth radii on, size alone does not tell a planet from a brown dwarf or a small star. So I need a limit on its mass. The NASA Exoplanet Archive lists planets up to 30 Jupiter masses ([Christiansen et al. 2025](https://doi.org/10.3847/PSJ/ade3c2)).

TOI-3939.01. Because giant planets, brown dwarfs, and small stars overlap in size above 8 Earth radii, transit odds alone cannot separate them. Using Gaia DR4 epoch radial velocities on a circular orbit (with host-star mass at +1σ), I place a 3σ upper mass limit below 30 Jupiter masses, within the NASA Exoplanet Archive planetary ceiling, though above the 13 Jupiter-mass IAU deuterium-burning boundary, and report the residual probability of a heavier or eccentric companion. The limit is 29.09 Jupiter masses. Including eccentric orbits, the probability of at least 30 Jupiter masses is 1.2e-05.

![Folded light and single transits of TOI-3939.01, period 2.34665 days](TOI-3939.01_transit.svg)

## Who found it

- In the lists I searched, TOI-3939.01 was first listed by the TESS project on 2021-06-23 (UTC); newly validated here. Also listed by Martinho and Valizadegan in Zenodo record 17707413, 2025-12-10 (UTC). eumemic/exoplanets on GitHub (2026) and the TESS mission's own signal search detected the signal too.

A search of 48 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 76 repeating dips of TOI-3939.01 every 2.34665 days. One dip of TOI-3939.01, on barycentric Julian day 2460434.34, reads 11,756 ± 1,868 parts per million where the others give 23,746. Something else may overlap it, or the dip may be missing.
- Two independent programs found the period from the light curves without using any target list.
- TOI-3939.01 has the size of a giant planet. In a blind test with planted giant planets in TESS light, 1 of 1643 recovered periods was wrong. In another blind test my rules stopped the false giants, but they stop many real ones too ([RULES.md](RULES.md)).
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.022 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found


TOI-3939.01 — 2 more findings (1 work) could count against it: the place of the dip. My own measurements answer each one. Shift in the pixel image 0.6031 arcseconds. Chance the dip is on this star 1, above the threshold for a clear location (about 0.9933). 1 more lists it or says less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic), Gemini (Google) and Codex (OpenAI) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/4209a4bd0966/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-3939_TIC-366115856.json](TOI-3939_TIC-366115856.json).
- Public light-curve file list: [TOI-3939_TIC-366115856_light-curve-files.csv](TOI-3939_TIC-366115856_light-curve-files.csv).
- Folded light and transit tables: [TOI-3939.01_transit_folded_light.csv](TOI-3939.01_transit_folded_light.csv) (the numbers of the picture), [TOI-3939.01_folded-light.csv](TOI-3939.01_folded-light.csv), [TOI-3939.01_transits.csv](TOI-3939.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/4209a4bd0966/src/astronomy/again.py) (`python3 ../../programs/4209a4bd0966/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/4209a4bd0966/src/astronomy/twice.py --odds .` (or [twice](../../programs/4209a4bd0966/tools/twice)).
- Star identifiers: TOI-3939, TIC 366115856, Gaia DR3 and DR4 2209980649137614080, 2MASS J23464998+6651390, WISE J234649.99+665138.9.
- Alternate spellings: TOI3939, TIC-366115856, TIC366115856.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-02: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
