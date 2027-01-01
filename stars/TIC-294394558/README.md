# TIC 294394558: 2 statistically validated planets, .01 (18.2456 days), .02 (10.9005 days)

> Updated on 2026-12-30: added signal 01.

> Updated on 2026-12-31: corrected who listed the signal first.

TIC 294394558, 215 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia. I first published TOI-6484 b (TIC 294394558.01) in December 2026 (DOI below) and measure it again here with one program; nothing here is a new discovery.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 294394558.01 | 18.24563 | 4.24 | 0.41 % | 0.14 % | 0.09 % | validated |
| TIC 294394558.02 | 10.90047 | 3.43 | 0.86 % | 0.3 % | 0.16 % | validated |

- TIC 294394558.01: first published on 2026-12-19, [10.5281/zenodo.25423081](https://doi.org/10.5281/zenodo.25423081); measured again with the current program. Period 18.24563 days then, 18.24563 days now; radius 4.32 Earth radii then, 4.24 Earth radii now.

![Folded light and single transits of TIC 294394558.01, period 18.24563 days](TIC-294394558.01_transit.svg)

![Folded light and single transits of TIC 294394558.02, period 10.90047 days](TIC-294394558.02_transit.svg)

## Who found it

- In the lists I searched, TIC 294394558.01 was first listed by TESS project on 2023-06-15.
- In the lists I searched, TIC 294394558.02 was first listed by Lafarga and co-authors in Zenodo record 19661443 on 2026-03-25, and again by the Bayesian Exoplanets catalogue on 2026-05-20, and by the Exoplanet Follow-up Observing Program (ExoFOP) user lafargamagro on 2026-08-27.

A search of 45 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, ESO and Gemini did not answer on 2026-12-28. AI readers also checked 6 earlier works for this signal, notably [Lafarga et al. 2026 (zenodo:19661442)](https://zenodo.org/records/19661443), [github:eumemic/exoplanets](https://github.com/eumemic/exoplanets/tree/e2eee928fd62), and found no prior validation. Earlier work was searched on 2026-12-19, before the first publication on 2026-12-19 ([10.5281/zenodo.25423081](https://doi.org/10.5281/zenodo.25423081)).

## Why these pass as planets

- Public TESS light curves show 13 dips of TIC 294394558.01 (18.24563 days) and 25 dips of TIC 294394558.02 (10.90047 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.09 percent and 0.16 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-294394558.json](TIC-294394558.json).
- Public light-curve file list: [TIC-294394558_light-curve-files.csv](TIC-294394558_light-curve-files.csv).
- Folded light and transit tables: [TIC-294394558.01_transit_folded_light.csv](TIC-294394558.01_transit_folded_light.csv) (the numbers of the picture), [TIC-294394558.01_folded-light.csv](TIC-294394558.01_folded-light.csv), [TIC-294394558.01_transits.csv](TIC-294394558.01_transits.csv), [TIC-294394558.02_transit_folded_light.csv](TIC-294394558.02_transit_folded_light.csv) (the numbers of the picture), [TIC-294394558.02_folded-light.csv](TIC-294394558.02_folded-light.csv), [TIC-294394558.02_transits.csv](TIC-294394558.02_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 294394558, TOI-6484, Gaia DR3 and DR4 5490834595214450432, 2MASS J07171759-5407028, WISE J071717.53-540702.2.
- Alternate spellings: TIC-294394558, TIC294394558, TOI6484.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
