# TOI-4085.01: a statistically validated planet, 9.7 Earth radii, 2.8284 days (TIC 336840314)

TOI-4085.01 is a statistically validated planet around TOI-4085 (TIC 336840314), 292 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-4085.01 | 2.82844 | 9.67 | 1 % | 0.52 % | 0.29 % | validated |

I use Gaia Data Release 4 (DR4) and the International Astronomical Union (IAU) boundary.

TOI-4085.01 has 9.67 Earth radii. From 8 Earth radii on, size alone does not tell a planet from a brown dwarf or a small star. So I need a limit on its mass. The NASA Exoplanet Archive lists planets up to 30 Jupiter masses ([Christiansen et al. 2025](https://doi.org/10.3847/PSJ/ade3c2)).

TOI-4085.01. Because giant planets, brown dwarfs, and small stars overlap in size above 8 Earth radii, transit odds alone cannot separate them. Using Gaia DR4 epoch radial velocities on a circular orbit (with host-star mass at +1σ), I place a 3σ upper mass limit below 30 Jupiter masses, within the NASA Exoplanet Archive planetary ceiling, and below the 13 Jupiter-mass IAU deuterium-burning boundary, and report the residual probability of a heavier or eccentric companion. The limit is 8.05 Jupiter masses. Including eccentric orbits, the probability of at least 30 Jupiter masses is 9.81e-18.

![Folded light and single transits of TOI-4085.01, period 2.82844 days](TOI-4085.01_transit.svg)

## Who found it

- In the lists I searched, TOI-4085.01 was first listed by the TESS project on 2021-06-23 (UTC); newly validated here. Also listed by Martinho and Valizadegan in Zenodo record 17707413, 2025-12-10 (UTC); Zenodo record 18355195, 2026-01-23 (UTC); Zenodo record 23680668, 2026-10-27 (UTC); 1 more in the star's record. The TESS mission's own signal search detected the signal too.

A search of 49 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 36 repeating dips of TOI-4085.01 every 2.82844 days. One dip of TOI-4085.01, on barycentric Julian day 2460318.22, reads 6,789 ± 645 parts per million where the others give 9,460. Something else may overlap it, or the dip may be missing.
- Two independent programs found the period from the light curves without using any target list.
- TOI-4085.01 has the size of a giant planet. In a blind test with planted giant planets in TESS light, 1 of 1643 recovered periods was wrong. In another blind test my rules stopped the false giants, but they stop many real ones too ([RULES.md](RULES.md)).
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.29 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- TOI-4085.01, [bayesianexoplanets/bayesianexoplanets.github.io](<https://github.com/bayesianexoplanets/bayesianexoplanets.github.io/blob/21173579556f/tess_planets.csv>): chance of another cause 0.1938, above my limit of 0.015. ([source](record/finding_sources.json))
- TOI-4085.01, [The Bayesian Exoplanets catalogue](<https://bayesianexoplanets.github.io>): chance of another cause 0.1938, above my limit of 0.015. ([source](record/finding_sources.json))
- What I measure for TOI-4085.01: chance of another cause 0.2931%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))

TOI-4085.01 — 4 more findings (3 works) could count against it: the place of the dip, a companion and the shape of the dip. My own measurements answer each one. Shift in the pixel image 0.382 arcseconds. Chance the dip is on this star 1, above the threshold for a clear location (about 0.9933). Gaia motion error for one star 0.9874, below my limit of 1.4. 60 Gaia speeds with a median of -29.6 kilometres per second. The speeds are consistent with the timing of the dips (fitted swing 0.004328 ± 0.3739 kilometres per second). Difference between odd and even dips 1.231 sigma, below my limit of 3 sigma. Strongest second dip 3.354 sigma. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic), Gemini (Google) and Codex (OpenAI) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/4a8a563e39dd/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-4085_TIC-336840314.json](TOI-4085_TIC-336840314.json).
- Public light-curve file list: [TOI-4085_TIC-336840314_light-curve-files.csv](TOI-4085_TIC-336840314_light-curve-files.csv).
- Folded light and transit tables: [TOI-4085.01_transit_folded_light.csv](TOI-4085.01_transit_folded_light.csv) (the numbers of the picture), [TOI-4085.01_folded-light.csv](TOI-4085.01_folded-light.csv), [TOI-4085.01_transits.csv](TOI-4085.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/4a8a563e39dd/src/astronomy/again.py) (`python3 ../../programs/4a8a563e39dd/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/4a8a563e39dd/src/astronomy/twice.py --odds .` (or [twice](../../programs/4a8a563e39dd/tools/twice)).
- Star identifiers: TOI-4085, TIC 336840314, Gaia DR3 and DR4 4537654835377535360, 2MASS J18472053+2625045, WISE J184720.53+262504.2.
- Alternate spellings: TOI4085, TIC-336840314, TIC336840314.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-02: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
