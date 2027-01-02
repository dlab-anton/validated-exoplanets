# TOI-3214.01: a statistically validated planet, 13.8 Earth radii, 5.7760 days (TIC 312508092)

TOI-3214.01 is a statistically validated planet around TOI-3214 (TIC 312508092), 393 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-3214.01 | 5.77603 | 13.75 | 0.33 % | 0.2 % | 0.0023 % | validated |

I use Gaia Data Release 4 (DR4) and the International Astronomical Union (IAU) boundary.

TOI-3214.01 has 13.75 Earth radii. From 8 Earth radii on, size alone does not tell a planet from a brown dwarf or a small star. So I need a limit on its mass. The NASA Exoplanet Archive lists planets up to 30 Jupiter masses ([Christiansen et al. 2025](https://doi.org/10.3847/PSJ/ade3c2)).

TOI-3214.01. Because giant planets, brown dwarfs, and small stars overlap in size above 8 Earth radii, transit odds alone cannot separate them. Using Gaia DR4 epoch radial velocities on a circular orbit (with host-star mass at +1σ), I place a 3σ upper mass limit below 30 Jupiter masses, within the NASA Exoplanet Archive planetary ceiling, though above the 13 Jupiter-mass IAU deuterium-burning boundary, and report the residual probability of a heavier or eccentric companion. The limit is 20.14 Jupiter masses. Including eccentric orbits, the probability of at least 30 Jupiter masses is 4.89e-08.

![Folded light and single transits of TOI-3214.01, period 5.77603 days](TOI-3214.01_transit.svg)

## Who found it

- In the lists I searched, TOI-3214.01 was first listed by the TESS project on 2021-06-04 (UTC); newly validated here. Also listed by Martinho and Valizadegan in Zenodo record 17707413, 2025-12-10 (UTC). The TESS mission's own signal search detected the signal too.

A search of 46 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 19 repeating dips of TOI-3214.01 every 5.77603 days. 2 dips of TOI-3214.01 do not read as deep as the others, so something else lies on them or they are missing.
- Two independent programs found the period from the light curves without using any target list.
- TOI-3214.01 has the size of a giant planet. In a blind test with planted giant planets in TESS light, 1 of 1643 recovered periods was wrong. In another blind test my rules stopped the false giants, but they stop many real ones too ([RULES.md](RULES.md)).
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.0024 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- TOI-3214.01, [The Bayesian Exoplanets catalogue](<https://bayesianexoplanets.github.io>): chance of another cause 0.02044, above my limit of 0.015. ([source](record/finding_sources.json))
- What I measure for TOI-3214.01: chance of another cause 0.002355%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))

TOI-3214.01 — 2 more findings (1 work) could count against it: the chance of another cause and neighbouring stars. My own measurements answer each one. 3 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic), Gemini (Google) and Codex (OpenAI) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/4209a4bd0966/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-3214_TIC-312508092.json](TOI-3214_TIC-312508092.json).
- Public light-curve file list: [TOI-3214_TIC-312508092_light-curve-files.csv](TOI-3214_TIC-312508092_light-curve-files.csv).
- Folded light and transit tables: [TOI-3214.01_transit_folded_light.csv](TOI-3214.01_transit_folded_light.csv) (the numbers of the picture), [TOI-3214.01_folded-light.csv](TOI-3214.01_folded-light.csv), [TOI-3214.01_transits.csv](TOI-3214.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/4209a4bd0966/src/astronomy/again.py) (`python3 ../../programs/4209a4bd0966/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/4209a4bd0966/src/astronomy/twice.py --odds .` (or [twice](../../programs/4209a4bd0966/tools/twice)).
- Star identifiers: TOI-3214, TIC 312508092, Gaia DR3 and DR4 6089099895749223680, 2MASS J14024286-5251475, WISE J140242.85-525147.6.
- Alternate spellings: TOI3214, TIC-312508092, TIC312508092.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-02: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
