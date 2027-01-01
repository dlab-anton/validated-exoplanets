# TIC 279539750: 2 statistically validated planets, .91 (10.8697 days), .92 (2.8988 days)

> Updated on 2026-12-31: checked candidate listings, known planets and dip descriptions.

TIC 279539750, 284 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 279539750.91 | 10.86968 | 3.48 | 1.3 % | 0.7 % | 0.47 % | validated |
| TIC 279539750.92 | 2.89883 | 2.33 | 3 % | 1.2 % | 0.66 % | validated |

![Folded light and single transits of TIC 279539750.91, period 10.86968 days](TIC-279539750.91_transit.svg)

![Folded light and single transits of TIC 279539750.92, period 2.89883 days](TIC-279539750.92_transit.svg)

## Who found it

- In the lists I searched, TIC 279539750.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.
- TIC 279539750.92 was not in any public candidate list I searched.

A search of 49 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why these pass as planets

- Public TESS light curves show 6 dips of TIC 279539750.91 (10.86968 days) and 25 dips of TIC 279539750.92 (2.89883 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images rule out most nearby stars as the source of the dips: 8 of 9 for .92. The false-positive probability counts the other one.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.47 percent and 0.66 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .92: with public TRICERATOPS alone it would not pass (3 %); Gaia's limits on unseen companions bring it down.
- One external automated catalogue flagged a signal here as doubtful without settling it.

## What others doubted, and what I found

- TIC 279539750.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): a neighbouring star is close enough to be the source of the dip.
- TIC 279539750.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 279539750.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the odds of a false alarm came out above the limit.
- What I measure for TIC 279539750.91: false-positive probability 0.47 percent, nearby false-positive probability 0.0003 percent, on-target probability 0.9992, signal-to-noise 10.0 sigma (`fpp_91.json`). All rules hold, also those for the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-279539750.json](TIC-279539750.json).
- Public light-curve file list: [TIC-279539750_light-curve-files.csv](TIC-279539750_light-curve-files.csv).
- Folded light and transit tables: [TIC-279539750.91_transit_folded_light.csv](TIC-279539750.91_transit_folded_light.csv) (the numbers of the picture), [TIC-279539750.91_folded-light.csv](TIC-279539750.91_folded-light.csv), [TIC-279539750.91_transits.csv](TIC-279539750.91_transits.csv), [TIC-279539750.92_transit_folded_light.csv](TIC-279539750.92_transit_folded_light.csv) (the numbers of the picture), [TIC-279539750.92_folded-light.csv](TIC-279539750.92_folded-light.csv), [TIC-279539750.92_transits.csv](TIC-279539750.92_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 279539750, Gaia DR3 and DR4 3012100353261880576, 2MASS J05412577-0949069, WISE J054125.77-094906.8, APASS 3063333.
- Alternate spellings: TIC-279539750, TIC279539750.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
