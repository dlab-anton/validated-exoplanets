# TOI-3414.01: a statistically validated planet, 11.8 Earth radii, 9.7356 days (TIC 131348451)

TOI-3414.01 is a statistically validated planet around TOI-3414 (TIC 131348451), 537 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-3414.01 | 9.73558 | 11.81 | 0.7 % | 0.41 % | 0.023 % | validated |

I use Gaia Data Release 4 (DR4) and the International Astronomical Union (IAU) boundary.

TOI-3414.01 has 11.81 Earth radii. From 8 Earth radii on, size alone does not tell a planet from a brown dwarf or a small star. So I need a limit on its mass. The NASA Exoplanet Archive lists planets up to 30 Jupiter masses ([Christiansen et al. 2025](https://doi.org/10.3847/PSJ/ade3c2)).

TOI-3414.01. Because giant planets, brown dwarfs, and small stars overlap in size above 8 Earth radii, transit odds alone cannot separate them. Using Gaia DR4 epoch radial velocities on a circular orbit (with host-star mass at +1σ), I place a 3σ upper mass limit below 30 Jupiter masses, within the NASA Exoplanet Archive planetary ceiling, though above the 13 Jupiter-mass IAU deuterium-burning boundary, and report the residual probability of a heavier or eccentric companion. The limit is 21.84 Jupiter masses. Including eccentric orbits, the probability of at least 30 Jupiter masses is 7.55e-07.

![Folded light and single transits of TOI-3414.01, period 9.73558 days](TOI-3414.01_transit.svg)

## Who found it

- In the lists I searched, TOI-3414.01 was first listed by the TESS project on 2021-06-16 (UTC); newly validated here. Also listed by Roth et al. 2026, 2026-01-21 (UTC); the Bayesian Exoplanets catalogue (Robnik, Seljak and colleagues), 2026-05-19 (UTC); Zenodo record 23680792, 2026-10-27 (UTC). The TESS mission's own signal search detected the signal too.

A search of 46 public lists and archives on 2027-01-02 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, HAL, NASA Technical Reports Server, DataCite, Europe PMC, Semantic Scholar, ESO, DACE and Gemini did not answer on 2027-01-02.

## Why it passes as a planet

- Public TESS light curves show 13 repeating dips of TOI-3414.01 every 9.73558 days.
- Two independent programs found the period from the light curves without using any target list.
- TOI-3414.01 has the size of a giant planet. In a blind test with planted giant planets in TESS light, 1 of 1643 recovered periods was wrong. In another blind test my rules stopped the false giants, but they stop many real ones too ([RULES.md](RULES.md)).
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.023 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- One external automated catalogue flagged a signal here as doubtful without settling it.

## What others doubted, and what I found

- TOI-3414.01, [bayesianexoplanets/bayesianexoplanets.github.io](<https://github.com/bayesianexoplanets/bayesianexoplanets.github.io/blob/21173579556f/tess_planets.csv>): chance of another cause 0.1682, above my limit of 0.015. ([source](record/finding_sources.json))
- TOI-3414.01, [The Bayesian Exoplanets catalogue](<https://bayesianexoplanets.github.io>): chance of another cause 0.1682, above my limit of 0.015. ([source](record/finding_sources.json))
- What I measure for TOI-3414.01: chance of another cause 0.02314%, below my limit of 1.5%. Chance of a nearby source 5.7e-07%, below my limit of 0.1%. ([source](record/finding_sources.json))

TOI-3414.01 — 2 more findings (1 work) could count against it: neighbouring stars. My own measurements answer each one. 2 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic), Gemini (Google) and Codex (OpenAI) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/4a8a563e39dd/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-3414_TIC-131348451.json](TOI-3414_TIC-131348451.json).
- Public light-curve file list: [TOI-3414_TIC-131348451_light-curve-files.csv](TOI-3414_TIC-131348451_light-curve-files.csv).
- Folded light and transit tables: [TOI-3414.01_transit_folded_light.csv](TOI-3414.01_transit_folded_light.csv) (the numbers of the picture), [TOI-3414.01_folded-light.csv](TOI-3414.01_folded-light.csv), [TOI-3414.01_transits.csv](TOI-3414.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/4a8a563e39dd/src/astronomy/again.py) (`python3 ../../programs/4a8a563e39dd/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/4a8a563e39dd/src/astronomy/twice.py --odds .` (or [twice](../../programs/4a8a563e39dd/tools/twice)).
- Star identifiers: TOI-3414, TIC 131348451, Gaia DR3 and DR4 5539309382828348288, 2MASS J07514012-3648563, WISE J075140.11-364856.3.
- Alternate spellings: TOI3414, TIC-131348451, TIC131348451.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-02: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
