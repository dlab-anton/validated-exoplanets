# TOI-4845.01: a statistically validated planet, 11.9 Earth radii, 4.2188 days (TIC 26305150)

TOI-4845.01 is a statistically validated planet around TOI-4845 (TIC 26305150), 826 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-4845.01 | 4.21881 | 11.89 | 1.3 % | 0.87 % | 0.079 % | validated |

I use Gaia Data Release 4 (DR4) and the International Astronomical Union (IAU) boundary.

TOI-4845.01 has 11.89 Earth radii. From 8 Earth radii on, size alone does not tell a planet from a brown dwarf or a small star. So I need a limit on its mass. The NASA Exoplanet Archive lists planets up to 30 Jupiter masses ([Christiansen et al. 2025](https://doi.org/10.3847/PSJ/ade3c2)).

TOI-4845.01. Because giant planets, brown dwarfs, and small stars overlap in size above 8 Earth radii, transit odds alone cannot separate them. Using Gaia DR4 epoch radial velocities on a circular orbit (with host-star mass at +1σ), I place a 3σ upper mass limit below 30 Jupiter masses, within the NASA Exoplanet Archive planetary ceiling, though above the 13 Jupiter-mass IAU deuterium-burning boundary, and report the residual probability of a heavier or eccentric companion. The limit is 27.75 Jupiter masses. Including eccentric orbits, the probability of at least 30 Jupiter masses is 3.92e-05.

![Folded light and single transits of TOI-4845.01, period 4.21881 days](TOI-4845.01_transit.svg)

## Who found it

- In the lists I searched, TOI-4845.01 was first listed by the TESS project on 2021-12-21 (UTC); newly validated here. Also listed by Martinho and Valizadegan in Zenodo record 17707413, 2025-12-10 (UTC); Berger et al. 2026. The TESS mission's own signal search detected the signal too.

A search of 49 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 21 repeating dips of TOI-4845.01 every 4.21881 days.
- Two independent programs found the period from the light curves without using any target list.
- TOI-4845.01 has the size of a giant planet. In a blind test with planted giant planets in TESS light, 1 of 1643 recovered periods was wrong. In another blind test my rules stopped the false giants, but they stop many real ones too ([RULES.md](RULES.md)).
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.083 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found


TOI-4845.01 — 2 more findings (2 works) could count against it: the chance of another cause and neighbouring stars. My own measurements answer each one. Chance of another cause 0.0832%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic), Gemini (Google) and Codex (OpenAI) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ce31ddf8fef5/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-4845_TIC-26305150.json](TOI-4845_TIC-26305150.json).
- Public light-curve file list: [TOI-4845_TIC-26305150_light-curve-files.csv](TOI-4845_TIC-26305150_light-curve-files.csv).
- Folded light and transit tables: [TOI-4845.01_transit_folded_light.csv](TOI-4845.01_transit_folded_light.csv) (the numbers of the picture), [TOI-4845.01_folded-light.csv](TOI-4845.01_folded-light.csv), [TOI-4845.01_transits.csv](TOI-4845.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ce31ddf8fef5/src/astronomy/again.py) (`python3 ../../programs/ce31ddf8fef5/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ce31ddf8fef5/src/astronomy/twice.py --odds .` (or [twice](../../programs/ce31ddf8fef5/tools/twice)).
- Star identifiers: TOI-4845, TIC 26305150, Gaia DR3 and DR4 3768653280470227328, 2MASS J10153852-0919287, WISE J101538.51-091928.8.
- Alternate spellings: TOI4845, TIC-26305150, TIC26305150.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-02: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
