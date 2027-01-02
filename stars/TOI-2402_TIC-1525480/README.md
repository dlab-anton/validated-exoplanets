# TOI-2402.01: a statistically validated planet, 8.4 Earth radii, 5.5095 days (TIC 1525480)

TOI-2402.01 is a statistically validated planet around TOI-2402 (TIC 1525480), 335 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-2402.01 | 5.50950 | 8.45 | 2.8 % | 1.4 % | 1.3 % | validated |

I use Gaia Data Release 4 (DR4) and the International Astronomical Union (IAU) boundary.

TOI-2402.01 has 8.45 Earth radii. From 8 Earth radii on, size alone does not tell a planet from a brown dwarf or a small star. So I need a limit on its mass. The NASA Exoplanet Archive lists planets up to 30 Jupiter masses ([Christiansen et al. 2025](https://doi.org/10.3847/PSJ/ade3c2)).

TOI-2402.01. Because giant planets, brown dwarfs, and small stars overlap in size above 8 Earth radii, transit odds alone cannot separate them. Using Gaia DR4 epoch radial velocities on a circular orbit (with host-star mass at +1σ), I place a 3σ upper mass limit below 30 Jupiter masses, within the NASA Exoplanet Archive planetary ceiling, though above the 13 Jupiter-mass IAU deuterium-burning boundary, and report the residual probability of a heavier or eccentric companion. The limit is 27.58 Jupiter masses. Including eccentric orbits, the probability of at least 30 Jupiter masses is 0.000865.

![Folded light and single transits of TOI-2402.01, period 5.50950 days](TOI-2402.01_transit.svg)

## Who found it

- TOI-2402.01 was reported earlier by the Exoplanet Follow-up Observing Program (ExoFOP) user montalto (2020) and Montalto et al. 2020. The order of the reports is unknown. The TESS mission's own signal search detected the signal too.

A search of 46 public lists and archives on 2027-01-02 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, HAL, NASA Technical Reports Server, DataCite, Europe PMC, Semantic Scholar, ESO, DACE and Gemini did not answer on 2027-01-02.

## Why it passes as a planet

- Public TESS light curves show 18 repeating dips of TOI-2402.01 every 5.50950 days.
- Two independent programs found the period from the light curves without using any target list.
- TOI-2402.01 has the size of a giant planet. In a blind test with planted giant planets in TESS light, 1 of 1643 recovered periods was wrong. In another blind test my rules stopped the false giants, but they stop many real ones too ([RULES.md](RULES.md)).
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1.4 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.8 %); Gaia's limits on unseen companions bring it down.
- One external automated catalogue flagged a signal here as doubtful without settling it.

## What others doubted, and what I found

- TOI-2402.01, [bayesianexoplanets/bayesianexoplanets.github.io](<https://github.com/bayesianexoplanets/bayesianexoplanets.github.io/blob/21173579556f/tess_planets.csv>): chance of another cause 0.1388, above my limit of 0.015. ([source](record/finding_sources.json))
- TOI-2402.01, [The Bayesian Exoplanets catalogue](<https://bayesianexoplanets.github.io>): chance of another cause 0.1388, above my limit of 0.015. ([source](record/finding_sources.json))
- What I measure for TOI-2402.01: chance of another cause 1.415%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))

## Use of AI

Claude (Anthropic), Gemini (Google) and Codex (OpenAI) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/4a8a563e39dd/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-2402_TIC-1525480.json](TOI-2402_TIC-1525480.json).
- Public light-curve file list: [TOI-2402_TIC-1525480_light-curve-files.csv](TOI-2402_TIC-1525480_light-curve-files.csv).
- Folded light and transit tables: [TOI-2402.01_transit_folded_light.csv](TOI-2402.01_transit_folded_light.csv) (the numbers of the picture), [TOI-2402.01_folded-light.csv](TOI-2402.01_folded-light.csv), [TOI-2402.01_transits.csv](TOI-2402.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/4a8a563e39dd/src/astronomy/again.py) (`python3 ../../programs/4a8a563e39dd/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/4a8a563e39dd/src/astronomy/twice.py --odds .` (or [twice](../../programs/4a8a563e39dd/tools/twice)).
- Star identifiers: TOI-2402, TIC 1525480, Gaia DR3 and DR4 3748285171163441792, 2MASS J10260666-1715456, WISE J102606.65-171545.9.
- Alternate spellings: TOI2402, TIC-1525480, TIC1525480.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-02: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
