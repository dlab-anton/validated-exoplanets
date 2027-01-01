# TIC 262843927: 3 statistically validated planets, .91 (14.5169 days), .92 (24.1089 days), .93 (30.2344 days)

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2026-12-31: says in the noise rule that the signal came from my own search.

TIC 262843927, 83 parsecs away, has 3 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 262843927.91 | 14.51689 | 1.90 | 4.2 % | 0.87 % | 0.54 % | validated |
| TIC 262843927.92 | 24.10890 | 1.96 | 2.8 % | 0.55 % | 0.35 % | validated |
| TIC 262843927.93 | 30.23437 | 1.90 | 3.1 % | 0.6 % | 0.39 % | validated |

![Folded light and single transits of TIC 262843927.91, period 14.51689 days](TIC-262843927.91_transit.svg)

![Folded light and single transits of TIC 262843927.92, period 24.10890 days](TIC-262843927.92_transit.svg)

![Folded light and single transits of TIC 262843927.93, period 30.23437 days](TIC-262843927.93_transit.svg)

## Who found it

- In the lists I searched, TIC 262843927.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-08.
- In the lists I searched, TIC 262843927.92 was first listed by eumemic/exoplanets on GitHub on 2026-10-08.
- In the lists I searched, TIC 262843927.93 was first listed by AClaybrook/tess-planet-candidates on GitHub on 2026-12-01.

A search of 43 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why these pass as planets

- Public TESS light curves show 46 repeating dips across 3 signals, with periods from 14.51689 to 30.23437 days.
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.35 percent to 0.54 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Without the pixel-image check, all 3 signals still have false-positive probabilities of 0.35 percent to 0.54 percent and pass validation.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .91: with public TRICERATOPS alone it would not pass (4.2 %); Gaia's limits on unseen companions bring it down.
- For .92: with public TRICERATOPS alone it would not pass (2.8 %); Gaia's limits on unseen companions bring it down.
- For .93: with public TRICERATOPS alone it would not pass (3.1 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TIC 262843927.92, [Edwards (2026)](https://zenodo.org/records/23541981): their catalogue flags a likely unresolved companion star.
- TIC 262843927.92, [Claybrook (2026)](https://zenodo.org/records/25648885): the odds of a false alarm came out above the limit.
- TIC 262843927.92, [Pinho (2026)](https://zenodo.org/records/23895440): their test puts the false-positive chance at 2.6 to 2.7 per cent.
- TIC 262843927.92, [transit-trials](https://github.com/derek/transit-trials): the dips hardly stand out from the other bumps in the light.
- TIC 262843927.92, [Faschian (2026)](https://arxiv.org/abs/2612.26493): the odds of a false alarm lie above the limit, and the signal is weak.
- TIC 262843927.92, [Pinho (2026)](https://zenodo.org/records/23895440): their pixel fit only weakly favours the star over a neighbour 54 arcseconds away.
- TIC 262843927.92, [Claybrook (2026)](https://zenodo.org/records/25737370): they saw transit depths change between years and suspected an unseen companion star.
- TIC 262843927.92, [Claybrook (2026)](https://zenodo.org/records/25737370): without finely tuned orbits, the outer pair is below about 4 Earth masses (95% confidence).
- TIC 262843927.92, [Observer note 48743 on ExoFOP](https://exofop.ipac.caltech.edu/tess/edit_obsnotes.php?id=262843927): a possible bound companion could explain why the star looks 0.3 magnitudes too bright.
- TIC 262843927.92, [Claybrook (2026)](https://zenodo.org/records/25737370): their false-positive chances ran 2.4 to 4.6 per cent from light curves alone.
- TIC 262843927.92, [Faschian (2026)](https://arxiv.org/abs/2612.26493): the table cuts off, with 3.9 per cent false-positive odds cited for the 14.52-day signal.
- What I measure for TIC 262843927.92: false-positive probability 0.35 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 11.2 sigma (`fpp_92.json`). All rules hold, also those for the source of the light, the strength of the signal and the odds.
- TIC 262843927.93, [Edwards (2026)](https://zenodo.org/records/23541981): their catalogue flags a likely unresolved companion star.
- TIC 262843927.93, [Claybrook (2026)](https://zenodo.org/records/25648885): the odds of a false alarm came out above the limit.
- TIC 262843927.93, [transit-trials](https://github.com/derek/transit-trials): the dips hardly stand out from the other bumps in the light.
- TIC 262843927.93, [Faschian (2026)](https://arxiv.org/abs/2612.26493): the odds of a false alarm lie above the limit, and the signal is weak.
- TIC 262843927.93, [Claybrook (2026)](https://zenodo.org/records/25737370): missing timing shifts leave open that one signal comes from another source.
- TIC 262843927.93, [Claybrook (2026)](https://zenodo.org/records/25737370): without finely tuned orbits, the outer pair is below about 4 Earth masses (95% confidence).
- TIC 262843927.93, [Observer note 48743 on ExoFOP](https://exofop.ipac.caltech.edu/tess/edit_obsnotes.php?id=262843927): a possible bound companion could explain why the star looks 0.3 magnitudes too bright.
- TIC 262843927.93, [Claybrook (2026)](https://zenodo.org/records/25737370): their false-positive chances ran 2.4 to 4.6 per cent from light curves alone.
- TIC 262843927.93, [Pinho (2026)](https://zenodo.org/records/23895440): their test puts the false-positive chance at 2.6 to 2.7 per cent.
- TIC 262843927.93, [Faschian (2026)](https://arxiv.org/abs/2612.26493): the table cuts off, with 3.9 per cent false-positive odds cited for the 14.52-day signal.
- What I measure for TIC 262843927.93: false-positive probability 0.39 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 10.4 sigma (`fpp_93.json`). All rules hold, also those for the source of the light, the strength of the signal and the odds.
- TIC 262843927.91, [Edwards (2026)](https://zenodo.org/records/23541981): their catalogue flags a likely unresolved companion star.
- TIC 262843927.91, [Claybrook (2026)](https://zenodo.org/records/25648885): the odds of a false alarm came out above the limit.
- TIC 262843927.91, [Pinho (2026)](https://zenodo.org/records/23895440): sector depths disagree, including a negative hold-out sector, and its sky location is unclear.
- TIC 262843927.91, [Pinho (2026)](https://zenodo.org/records/23895440): their test gives a false-positive chance of 5.1 to 7.5 per cent.
- TIC 262843927.91, [transit-trials](https://github.com/derek/transit-trials): the dips hardly stand out from the other bumps in the light.
- TIC 262843927.91, [Kunimoto et al. (2025)](https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/AJ/170/280/table4): their false-positive chance is 3.9 per cent, with a planet score of 0.74.
- TIC 262843927.91, [Faschian (2026)](https://arxiv.org/abs/2612.26493): the odds of a false alarm lie above the limit, and the signal is weak.
- TIC 262843927.91, [Claybrook (2026)](https://zenodo.org/records/25737370): they saw transit depths change between years and suspected an unseen companion star.
- TIC 262843927.91, [Observer note 48743 on ExoFOP](https://exofop.ipac.caltech.edu/tess/edit_obsnotes.php?id=262843927): possible bound companion; method-dependent dimming offsets of 4-9 arcseconds lack a common direction.
- TIC 262843927.91, [Claybrook (2026)](https://zenodo.org/records/25737370): their false-positive chances ran 2.4 to 4.6 per cent from light curves alone.
- TIC 262843927.91, [Pinho (2026)](https://zenodo.org/records/23895440): their test puts the false-positive chance at 2.6 to 2.7 per cent.
- TIC 262843927.91, [Faschian (2026)](https://arxiv.org/abs/2612.26493): the table cuts off, with 3.9 per cent false-positive odds cited for the 14.52-day signal.
- What I measure for TIC 262843927.91: false-positive probability 0.54 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 13.2 sigma (`fpp_91.json`). All rules hold, also those for the source of the light, the strength of the signal and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-262843927.json](TIC-262843927.json).
- Public light-curve file list: [TIC-262843927_light-curve-files.csv](TIC-262843927_light-curve-files.csv).
- Folded light and transit tables: [TIC-262843927.91_transit_folded_light.csv](TIC-262843927.91_transit_folded_light.csv) (the numbers of the picture), [TIC-262843927.91_folded-light.csv](TIC-262843927.91_folded-light.csv), [TIC-262843927.91_transits.csv](TIC-262843927.91_transits.csv), [TIC-262843927.92_transit_folded_light.csv](TIC-262843927.92_transit_folded_light.csv) (the numbers of the picture), [TIC-262843927.92_folded-light.csv](TIC-262843927.92_folded-light.csv), [TIC-262843927.92_transits.csv](TIC-262843927.92_transits.csv), [TIC-262843927.93_transit_folded_light.csv](TIC-262843927.93_transit_folded_light.csv) (the numbers of the picture), [TIC-262843927.93_folded-light.csv](TIC-262843927.93_folded-light.csv), [TIC-262843927.93_transits.csv](TIC-262843927.93_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 262843927, Gaia DR3 and DR4 4673750877131752832, 2MASS J03301756-6330065, WISE J033017.67-633005.8, APASS 29789338.
- Alternate spellings: TIC-262843927, TIC262843927.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
