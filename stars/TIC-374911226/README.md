# TIC 374911226.91: a statistically validated planet, 2.4 Earth radii, 10.0581 days

TIC 374911226.91 is a statistically validated planet around TIC 374911226, 285 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 374911226.91 | 10.05808 | 2.39 | 2.5 % | 1.1 % | 0.63 % | validated |

![Folded light and single transits of TIC 374911226.91, period 10.05808 days](TIC-374911226.91_transit.svg)

## Who found it

- In the lists I searched, TIC 374911226.91 was first listed by Lafarga and co-authors in Zenodo record 19661443 on 2026-04-20 (UTC); newly validated here. Also listed by Zenodo record 24761665, 2026-12-02 (UTC); AClaybrook/tess-planet-candidates on GitHub, 2026-12-23 (UTC); Claybrook in Zenodo record 25560509, 2026-12-23 (UTC); 1 more in the star's record.

A search of 42 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 88 repeating dips of TIC 374911226.91 every 10.05808 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.63 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.5 %); Gaia's limits on unseen companions bring it down.
- One external automated catalogue flagged a signal here as doubtful without settling it.

## What others doubted, and what I found

- TIC 374911226.91, [Claybrook (2026)](<https://zenodo.org/records/25560509>) (4 findings, one shown): chance of another cause 0.02847, above my limit of 0.015. ([source](record/finding_sources.json))
- TIC 374911226.91, [AClaybrook/tess-planet-candidates](<https://github.com/AClaybrook/tess-planet-candidates/blob/c65bb2bb74a0/data/planet_candidates.csv>) (4 findings, one shown): chance of another cause 0.02847, above my limit of 0.015. ([source](record/finding_sources.json))
- What I measure for TIC 374911226.91: chance of another cause 0.6296%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))
- TIC 374911226.91, [Nguyen (2026)](<https://zenodo.org/records/24761665>) (10 findings, one shown): chance of another cause 0.04307, above my limit of 0.015. `NFPP` = 0.001150 (chance of a nearby source), above my limit of 0.001. ([source](record/finding_sources.json))

TIC 374911226.91 — 6 more findings (2 works) could count against it: the chance of another cause and the shape of the dip. My own measurements answer each one. Difference between odd and even dips 0.2854 sigma, below my limit of 3 sigma. Strongest second dip 3.963 sigma. 5 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-374911226.json](TIC-374911226.json).
- Public light-curve file list: [TIC-374911226_light-curve-files.csv](TIC-374911226_light-curve-files.csv).
- Folded light and transit tables: [TIC-374911226.91_transit_folded_light.csv](TIC-374911226.91_transit_folded_light.csv) (the numbers of the picture), [TIC-374911226.91_folded-light.csv](TIC-374911226.91_folded-light.csv), [TIC-374911226.91_transits.csv](TIC-374911226.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 374911226, Gaia DR3 and DR4 4758677292700583936, 2MASS J05554143-6102531, WISE J055541.44-610253.1, WISE J055541.44-610253.2.
- Alternate spellings: TIC-374911226, TIC374911226.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
