# TOI-5187.91: a statistically validated planet, 4.2 Earth radii, 6.4625 days (TIC 441590110)

> Updated on 2027-01-02: corrected who first listed the signal.

TOI-5187.91 is a statistically validated planet around TOI-5187 (TIC 441590110), 439 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-5187.91 | 6.46250 | 4.15 | 2.3 % | 1.2 % | 0.59 % | validated |

![Folded light and single transits of TOI-5187.91, period 6.46250 days](TOI-5187.91_transit.svg)

## Who found it

- In the lists I searched, TOI-5187.91 was first listed by the Bayesian Exoplanets catalogue (Robnik, Seljak and colleagues) on 2026-05-20 (UTC); newly validated here. Also listed by eumemic/exoplanets on GitHub, 2026-10-08 (UTC). Brown in Zenodo record 23285522 (2026) detected the signal too.

A search of 49 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 27 repeating dips of TOI-5187.91 every 6.46250 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.59 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.3 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-5187.91, [eumemic/exoplanets](<https://github.com/eumemic/exoplanets/blob/e2eee928fd62/validation/gaia_companion_limits.csv>) (5 findings, one shown): chance of another cause 0.0192, above my limit of 0.015. ([source](record/finding_sources.json))
- TOI-5187.91, [ExoFOP observing notes](<https://exofop.ipac.caltech.edu/tess/edit_obsnotes.php?id=441590110>): “Brown (Zenodo, 2026-10-10, doi:10.5281/zenodo.23285522), who lists it (P = 6.46253 d) among leads rejected at his SNR check.” (note 49079). ([source](record/finding_sources.json))
- What I measure for TOI-5187.91: chance of another cause 0.5892%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))
- TOI-5187.91, [eumemic/exoplanets](<https://github.com/eumemic/exoplanets/blob/e2eee928fd62/validation/centroid_sectors.csv>) (2 findings, one shown): `p_target` = 0.451 (chance the dip is on this star), below my limit of about 0.9933. `offset` = 3.014. ([source](record/finding_sources.json))
- What I measure for TOI-5187.91: shift in the pixel image 1.267 arcseconds. Chance the dip is on this star 1, above the threshold for a clear location (about 0.9933). ([source](record/finding_sources.json))
- TOI-5187.91, [eumemic/exoplanets](<https://github.com/eumemic/exoplanets/blob/e2eee928fd62/results_public/tiers_earlier_candidates.csv>): chance of another cause 0.032, above my limit of 0.015. Chance the dip is on this star 0.45, below my limit of about 0.9933. ([source](record/finding_sources.json))

TOI-5187.91 — 15 more findings (2 works) could count against it: the chance of another cause and the place of the dip. My own measurements answer each one. 10 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/4209a4bd0966/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-5187_TIC-441590110.json](TOI-5187_TIC-441590110.json).
- Public light-curve file list: [TOI-5187_TIC-441590110_light-curve-files.csv](TOI-5187_TIC-441590110_light-curve-files.csv).
- Folded light and transit tables: [TOI-5187.91_transit_folded_light.csv](TOI-5187.91_transit_folded_light.csv) (the numbers of the picture), [TOI-5187.91_folded-light.csv](TOI-5187.91_folded-light.csv), [TOI-5187.91_transits.csv](TOI-5187.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/4209a4bd0966/src/astronomy/again.py) (`python3 ../../programs/4209a4bd0966/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/4209a4bd0966/src/astronomy/twice.py --odds .` (or [twice](../../programs/4209a4bd0966/tools/twice)).
- Star identifiers: TOI-5187, TIC 441590110, Gaia DR3 and DR4 1137101147191379840, 2MASS J07330551+7734399, WISE J073305.50+773439.7.
- Alternate spellings: TOI5187, TIC-441590110, TIC441590110.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-02: corrected who first listed the signal. Earlier versions remain in the repository log.
