# TIC 13202532.01: a statistically validated planet, 16.2 Earth radii, 5.5412 days

TIC 13202532.01 is a statistically validated planet around TIC 13202532, 581 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 13202532.01 | 5.54118 | 16.22 | 1.9 % | 1.3 % | 0.0021 % | validated |

I use Gaia Data Release 4 (DR4) and the International Astronomical Union (IAU) boundary.

TIC 13202532.01 has 16.22 Earth radii. From 8 Earth radii on, size alone does not tell a planet from a brown dwarf or a small star. So I need a limit on its mass. The NASA Exoplanet Archive lists planets up to 30 Jupiter masses ([Christiansen et al. 2025](https://doi.org/10.3847/PSJ/ade3c2)).

TIC 13202532.01. Because giant planets, brown dwarfs, and small stars overlap in size above 8 Earth radii, transit odds alone cannot separate them. Using Gaia DR4 epoch radial velocities on a circular orbit (with host-star mass at +1σ), I place a 3σ upper mass limit below 30 Jupiter masses, within the NASA Exoplanet Archive planetary ceiling, and below the 13 Jupiter-mass IAU deuterium-burning boundary, and report the residual probability of a heavier or eccentric companion. The limit is 7.93 Jupiter masses. Including eccentric orbits, the probability of at least 30 Jupiter masses is 1.38e-22.

![Folded light and single transits of TIC 13202532.01, period 5.54118 days](TIC-13202532.01_transit.svg)

## Who found it

- TIC 13202532.01 was also reported by the Exoplanet Follow-up Observing Program (ExoFOP) user bryant (2025), Bryant & Van Eylen 2025 and ExoFOP (date unknown). The order of the reports is unknown.

A search of 46 public lists and archives on 2027-01-02 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, HAL, NASA Technical Reports Server, DataCite, Europe PMC, Semantic Scholar, ESO, DACE and Gemini did not answer on 2027-01-02.

## Why it passes as a planet

- Public TESS light curves show 12 repeating dips of TIC 13202532.01 every 5.54118 days.
- Two independent programs found the period from the light curves without using any target list.
- TIC 13202532.01 has the size of a giant planet. In a blind test with planted giant planets in TESS light, 1 of 1643 recovered periods was wrong. In another blind test my rules stopped the false giants, but they stop many real ones too ([RULES.md](RULES.md)).
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.0021 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (1.9 %); Gaia's limits on unseen companions bring it down.

## Use of AI

Claude (Anthropic), Gemini (Google) and Codex (OpenAI) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ce31ddf8fef5/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-13202532.json](TIC-13202532.json).
- Public light-curve file list: [TIC-13202532_light-curve-files.csv](TIC-13202532_light-curve-files.csv).
- Folded light and transit tables: [TIC-13202532.01_transit_folded_light.csv](TIC-13202532.01_transit_folded_light.csv) (the numbers of the picture), [TIC-13202532.01_folded-light.csv](TIC-13202532.01_folded-light.csv), [TIC-13202532.01_transits.csv](TIC-13202532.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ce31ddf8fef5/src/astronomy/again.py) (`python3 ../../programs/ce31ddf8fef5/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ce31ddf8fef5/src/astronomy/twice.py --odds .` (or [twice](../../programs/ce31ddf8fef5/tools/twice)).
- Star identifiers: TIC 13202532, Gaia DR3 and DR4 4876164233297216512, 2MASS J05090453-2927424, WISE J050904.53-292742.4, TYC 6485-01139-1.
- Alternate spellings: TIC-13202532, TIC13202532.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-02: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
