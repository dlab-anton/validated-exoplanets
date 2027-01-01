# TIC 322307413: 2 statistically validated planets, .91 (13.6228 days), .92 (3.2257 days)

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2026-12-31: says in the noise rule that the signal came from my own search.

> Updated on 2026-12-31: corrected who listed the signal first.

TIC 322307413, 156 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 322307413.91 | 13.62284 | 2.39 | 5.3 % | 0.81 % | 0.41 % | validated |
| TIC 322307413.92 | 3.22574 | 1.65 | 8.9 % | 1.9 % | 0.98 % | validated |

![Folded light and single transits of TIC 322307413.91, period 13.62284 days](TIC-322307413.91_transit.svg)

![Folded light and single transits of TIC 322307413.92, period 3.22574 days](TIC-322307413.92_transit.svg)

## Who found it

- In the lists I searched, TIC 322307413.91 was first listed by Martinho and Valizadegan on 2025-12-10 in Zenodo record 17707413, and again by AClaybrook/tess-planet-candidates on GitHub on 2026-12-13.
- In the lists I searched, TIC 322307413.92 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.

A search of 43 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why these pass as planets

- Public TESS light curves show 13 dips of TIC 322307413.91 (13.62284 days) and 57 dips of TIC 322307413.92 (3.22574 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.41 percent and 0.98 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Without the pixel-image check, false-positive probabilities rise to 42 percent and 60 percent, so neither signal would pass validation.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .91: with public TRICERATOPS alone it would not pass (5.3 % and 2.7 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- For .92: with public TRICERATOPS alone it would not pass (8.9 % and 3.2 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- TIC 322307413.92 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- TIC 322307413.91, [Claybrook (2026)](https://zenodo.org/records/25648885): the odds of a false alarm came out above the limit.
- What I measure for TIC 322307413.91: false-positive probability 0.41 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 11.7 sigma (`fpp_91.json`). All rules hold, also those for the odds.
- TIC 322307413.92, [Claybrook (2026)](https://zenodo.org/records/25648885), [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the odds of a false alarm came out above the limit.
- TIC 322307413.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- What I measure for TIC 322307413.92: false-positive probability 0.98 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 10.1 sigma (`fpp_92.json`). All rules hold, also those for the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-322307413.json](TIC-322307413.json).
- Public light-curve file list: [TIC-322307413_light-curve-files.csv](TIC-322307413_light-curve-files.csv).
- Folded light and transit tables: [TIC-322307413.91_transit_folded_light.csv](TIC-322307413.91_transit_folded_light.csv) (the numbers of the picture), [TIC-322307413.91_folded-light.csv](TIC-322307413.91_folded-light.csv), [TIC-322307413.91_transits.csv](TIC-322307413.91_transits.csv), [TIC-322307413.92_transit_folded_light.csv](TIC-322307413.92_transit_folded_light.csv) (the numbers of the picture), [TIC-322307413.92_folded-light.csv](TIC-322307413.92_folded-light.csv), [TIC-322307413.92_transits.csv](TIC-322307413.92_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 322307413, Gaia DR3 and DR4 4904298841768986112, 2MASS J00595644-5835169, WISE J005956.42-583517.3, TYC 8479-01014-1.
- Alternate spellings: TIC-322307413, TIC322307413.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
