# TIC 320503836: 2 statistically validated planets, .91 (8.0063 days), .92 (15.6858 days)

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2026-12-31: says in the noise rule that the signal came from my own search.

TIC 320503836, 446 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 320503836.91 | 8.00633 | 2.89 | 1.6 % | 0.76 % | 0.41 % | validated |
| TIC 320503836.92 | 15.68577 | 2.97 | 1.3 % | 0.66 % | 0.4 % | validated |

![Folded light and single transits of TIC 320503836.91, period 8.00633 days](TIC-320503836.91_transit.svg)

![Folded light and single transits of TIC 320503836.92, period 15.68577 days](TIC-320503836.92_transit.svg)

## Who found it

- In the lists I searched, TIC 320503836.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.
- In the lists I searched, TIC 320503836.92 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.

A search of 48 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why these pass as planets

- Public TESS light curves show 108 dips of TIC 320503836.91 (8.00633 days) and 50 dips of TIC 320503836.92 (15.68577 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.41 percent and 0.4 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .91: with public TRICERATOPS alone it would not pass (1.6 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TIC 320503836.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 320503836.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their classifier flagged a low score of 0.771.
- What I measure for TIC 320503836.92: false-positive probability 0.4 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 11.5 sigma (`fpp_92.json`). All rules hold, also those for the source of the light and the odds.
- TIC 320503836.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- What I measure for TIC 320503836.91: false-positive probability 0.41 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 14.2 sigma (`fpp_91.json`). All rules hold, also those for the source of the light.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-320503836.json](TIC-320503836.json).
- Public light-curve file list: [TIC-320503836_light-curve-files.csv](TIC-320503836_light-curve-files.csv).
- Folded light and transit tables: [TIC-320503836.91_transit_folded_light.csv](TIC-320503836.91_transit_folded_light.csv) (the numbers of the picture), [TIC-320503836.91_folded-light.csv](TIC-320503836.91_folded-light.csv), [TIC-320503836.91_transits.csv](TIC-320503836.91_transits.csv), [TIC-320503836.92_transit_folded_light.csv](TIC-320503836.92_transit_folded_light.csv) (the numbers of the picture), [TIC-320503836.92_folded-light.csv](TIC-320503836.92_folded-light.csv), [TIC-320503836.92_transits.csv](TIC-320503836.92_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 320503836, Gaia DR3 and DR4 1434925415130632064, 2MASS J17380339+5945037, WISE J173803.38+594503.7, APASS 57820880.
- Alternate spellings: TIC-320503836, TIC320503836.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
