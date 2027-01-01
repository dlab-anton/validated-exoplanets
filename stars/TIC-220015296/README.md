# TIC 220015296: 2 statistically validated planets, .91 (13.6099 days), .92 (8.4766 days)

> Updated on 2026-12-31: corrected who listed the signal first.

TIC 220015296, 242 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 220015296.91 | 13.60994 | 2.62 | 1.6 % | 0.59 % | 0.31 % | validated |
| TIC 220015296.92 | 8.47662 | 2.32 | 3.5 % | 1.4 % | 0.72 % | validated |

![Folded light and single transits of TIC 220015296.91, period 13.60994 days](TIC-220015296.91_transit.svg)

![Folded light and single transits of TIC 220015296.92, period 8.47662 days](TIC-220015296.92_transit.svg)

## Who found it

- In the lists I searched, TIC 220015296.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-14.
- In the lists I searched, TIC 220015296.92 was first listed by eumemic/exoplanets on GitHub on 2026-10-14.

A search of 46 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why these pass as planets

- Public TESS light curves show 6 dips of TIC 220015296.91 (13.60994 days) and 17 dips of TIC 220015296.92 (8.47662 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.31 percent and 0.72 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .91: with public TRICERATOPS alone it would not pass (1.6 %); Gaia's limits on unseen companions bring it down.
- For .92: with public TRICERATOPS alone it would not pass (3.5 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TIC 220015296.91, [Patil (2026)](https://zenodo.org/records/25014343): their stacked search cut this signal for low signal-to-noise, at 8.01.
- TIC 220015296.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): a neighbouring star is close enough to be the source of the dip.
- TIC 220015296.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- What I measure for TIC 220015296.91: false-positive probability 0.31 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 6.9 sigma (`fpp_91.json`). All rules hold, also those for the source of the light and the strength of the signal.
- TIC 220015296.92, [Patil (2026)](https://zenodo.org/records/25014343): their search found another period for this star.
- TIC 220015296.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): a neighbouring star is close enough to be the source of the dip.
- TIC 220015296.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- What I measure for TIC 220015296.92: false-positive probability 0.72 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 8.0 sigma (`fpp_92.json`). All rules hold, also those for the source of the light, the strength of the signal and the period.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-220015296.json](TIC-220015296.json).
- Public light-curve file list: [TIC-220015296_light-curve-files.csv](TIC-220015296_light-curve-files.csv).
- Folded light and transit tables: [TIC-220015296.91_transit_folded_light.csv](TIC-220015296.91_transit_folded_light.csv) (the numbers of the picture), [TIC-220015296.91_folded-light.csv](TIC-220015296.91_folded-light.csv), [TIC-220015296.91_transits.csv](TIC-220015296.91_transits.csv), [TIC-220015296.92_transit_folded_light.csv](TIC-220015296.92_transit_folded_light.csv) (the numbers of the picture), [TIC-220015296.92_folded-light.csv](TIC-220015296.92_folded-light.csv), [TIC-220015296.92_transits.csv](TIC-220015296.92_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 220015296, Gaia DR3 and DR4 4936533228457166592, 2MASS J02092483-5218552, WISE J020924.86-521855.2, WISE J020924.89-521855.2.
- Alternate spellings: TIC-220015296, TIC220015296.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
