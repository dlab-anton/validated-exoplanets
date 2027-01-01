# TIC 390052853.91: a statistically validated planet, 1.7 Earth radii, 2.8122 days

> Updated on 2026-12-31: removed a remark that the scores of Lafarga et al. (2026) do not support.

TIC 390052853.91 is a statistically validated planet around TIC 390052853 (KIC 5250234), 179 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 390052853.91 | 2.81225 | 1.72 | 8.1 % | 2.1 % | 1.1 % | validated |

![Folded light and single transits of TIC 390052853.91, period 2.81225 days](TIC-390052853.91_transit.svg)

## Who found it

- In the lists I searched, TIC 390052853.91 was first listed by Lafarga and co-authors in Zenodo record 19661443 on 2026-03-25.

A search of 53 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 80 repeating dips of TIC 390052853.91 every 2.81225 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1.1 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (8.1 % and 2.6 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- TIC 390052853.91 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- TIC 390052853.91, [Reckling (2026)](https://zenodo.org/records/25660808): the odds of a false alarm lie far above the limit, and the signal is weak.
- TIC 390052853.91, [Reckling (2026)](https://zenodo.org/records/25660808): faint neighbours that vary could make the dip.
- TIC 390052853.91, [Claybrook (2026)](https://zenodo.org/records/25648885): the odds of a false alarm came out above the limit.
- TIC 390052853.91, [Lafarga et al. (2026)](https://zenodo.org/records/19661443): they give it a score of 0.99 on a scale where 1 means a planet and 0 a false positive of the kind they did not simulate.
- TIC 390052853.91, [Lafarga et al. (2026)](https://zenodo.org/records/19661443): the box search finds the signal only weakly.
- What I measure for TIC 390052853.91: false-positive probability 1.1 percent, nearby false-positive probability 0 percent, on-target probability 0.9982, signal-to-noise 8.6 sigma (`fpp_91.json`). All rules hold, also those for the source of the light, the strength of the signal and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-390052853.json](TIC-390052853.json).
- Public light-curve file list: [TIC-390052853_light-curve-files.csv](TIC-390052853_light-curve-files.csv).
- Folded light and transit tables: [TIC-390052853.91_transit_folded_light.csv](TIC-390052853.91_transit_folded_light.csv) (the numbers of the picture), [TIC-390052853.91_folded-light.csv](TIC-390052853.91_folded-light.csv), [TIC-390052853.91_transits.csv](TIC-390052853.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 390052853, KIC 5250234, Gaia DR3 and DR4 2098322769434665472, 2MASS J18483796+4026387, WISE J184837.93+402638.9.
- Alternate spellings: TIC-390052853, TIC390052853, KIC-5250234, KIC5250234.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
