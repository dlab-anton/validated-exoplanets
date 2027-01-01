# TOI-761: 2 statistically validated planets, .02 (1.8321 days), .01 (10.5558 days) (TIC 165317334)

> Updated on 2026-12-30: added earlier doubt notes and measurements for TOI-761.02.

> Updated on 2027-01-01: added signal 01. The odds of signal 02 were worked out again, because a companion of the star was listed since.

TOI-761 (TIC 165317334), 67 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-761.01 | 10.55576 | 2.46 | 1.3 % | 0.19 % | 0.12 % | validated |
| TOI-761.02 | 1.83212 | 1.19 | 4.5 % | 0.63 % | 0.42 % | validated |

![Folded light and single transits of TOI-761.01, period 10.55576 days](TOI-761.01_transit.svg)

![Folded light and single transits of TOI-761.02, period 1.83212 days](TOI-761.02_transit.svg)

## Who found it

- In the lists I searched, TOI-761.01 was first listed by the TESS project on 2019-06-11 (UTC); newly validated here. Also listed by Cacciapuoti et al. 2022; Martinho and Valizadegan in Zenodo record 17707413, 2025-12-10 (UTC); Zenodo record 25446210, 2026-12-20 (UTC); 1 more in the star's record. eumemic/exoplanets on GitHub (2026) and the TESS mission's own signal search detected the signal too.
- In the lists I searched, TOI-761.02 was first listed by TESS project on 2024-02-01.

A search of 47 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO and Gemini did not answer on 2026-12-28. AI readers also checked 18 earlier works for this signal, notably [zenodo:18355194](https://zenodo.org/records/18355195), [zenodo:25446285](https://zenodo.org/records/25446286), and found no prior validation.

## Why these pass as planets

- Public TESS light curves show 13 dips of TOI-761.01 (10.55576 days) and 75 dips of TOI-761.02 (1.83212 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.12 percent and 0.42 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .02: with public TRICERATOPS alone it would not pass (4.5 % and 1.3 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- One external automated catalogue flagged a signal here as doubtful without settling it.

## What others doubted, and what I found

- Giacalone et al. (January 2021, TESS sectors 1 to 26) gave TOI-761.01 a false-positive probability of 0.05 (limit 0.015) and a nearby one of 0.0278 (limit 0.001). I use 5 newer TESS sectors (2 to 13 transits, signal-to-noise ratio 13.2 to 21.5), pixel images excluding 21 neighbours, and Gaia companion limits.
- TOI-761.02, [The Bayesian Exoplanets catalogue](<https://bayesianexoplanets.github.io>): chance of another cause 0.3528, above my limit of 0.015. ([source](record/finding_sources.json))
- What I measure for TOI-761.02: chance of another cause 0.4244%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))
- TOI-761.01, [Vetting of 384 TESS objects of interest with TRICERATOPS and statistical validation of 12…](<https://ui.adsabs.harvard.edu/abs/2021AJ....161...24G>) (2 findings, one shown): chance of another cause 0.05, above my limit of 0.015. `NFPP` = 2.78e-02 (chance of a nearby source), above my limit of 0.001. ([source](record/finding_sources.json))
- TOI-761.01, [TRICERATOPS predictions for 384 TOIs (Giacalone+, 2021)](<https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/AJ/161/24/table7>): chance of another cause 0.05, above my limit of 0.015. `NFPP` = 2.78e-02 (chance of a nearby source), above my limit of 0.001. ([source](record/finding_sources.json))
- What I measure for TOI-761.01: chance of another cause 0.1221%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))
- TOI-761.01, [The Bayesian Exoplanets catalogue](<https://bayesianexoplanets.github.io>): chance of another cause 0.02813, above my limit of 0.015. ([source](record/finding_sources.json))

TOI-761.01 — 4 more findings (4 works) could count against it: the chance of another cause and the place of the dip. My own measurements answer each one. Shift in the pixel image 1.989 arcseconds. Chance the dip is on this star 1, above the threshold for a clear location (about 0.9933). 35 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-761_TIC-165317334.json](TOI-761_TIC-165317334.json).
- Public light-curve file list: [TOI-761_TIC-165317334_light-curve-files.csv](TOI-761_TIC-165317334_light-curve-files.csv).
- Folded light and transit tables: [TOI-761.01_transit_folded_light.csv](TOI-761.01_transit_folded_light.csv) (the numbers of the picture), [TOI-761.01_folded-light.csv](TOI-761.01_folded-light.csv), [TOI-761.01_transits.csv](TOI-761.01_transits.csv), [TOI-761.02_transit_folded_light.csv](TOI-761.02_transit_folded_light.csv) (the numbers of the picture), [TOI-761.02_folded-light.csv](TOI-761.02_folded-light.csv), [TOI-761.02_transits.csv](TOI-761.02_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-761, TIC 165317334, Gaia DR3 and DR4 3460168250866990848, 2MASS J11570326-3806169, WISE J115703.16-380617.1.
- Alternate spellings: TOI761, TIC-165317334, TIC165317334.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
