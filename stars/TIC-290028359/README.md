# TIC 290028359.91: a statistically validated planet, 3.9 Earth radii, 5.4472 days

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2026-12-31: corrected what other works say about the signal.

TIC 290028359.91 is a statistically validated planet around TIC 290028359, 399 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 290028359.91 | 5.44720 | 3.91 | 0.59 % | 0.31 % | 0.17 % | validated |

![Folded light and single transits of TIC 290028359.91, period 5.44720 days](TIC-290028359.91_transit.svg)

## Who found it

- In the lists I searched, TIC 290028359.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.

A search of 52 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 20 repeating dips of TIC 290028359.91 every 5.44720 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images rule out 10 of 12 nearby stars as the source of the dip. The false-positive probability counts the others.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.17 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- TIC 290028359.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 290028359.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): a neighbouring star is close enough to be the source of the dip.
- What I measure for TIC 290028359.91: false-positive probability 0.17 percent, nearby false-positive probability 1.1e-05 percent, on-target probability 0.8776, signal-to-noise 11.4 sigma (`fpp_91.json`). All rules hold, also those for the source of the light.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-290028359.json](TIC-290028359.json).
- Public light-curve file list: [TIC-290028359_light-curve-files.csv](TIC-290028359_light-curve-files.csv).
- Folded light and transit tables: [TIC-290028359.91_transit_folded_light.csv](TIC-290028359.91_transit_folded_light.csv) (the numbers of the picture), [TIC-290028359.91_folded-light.csv](TIC-290028359.91_folded-light.csv), [TIC-290028359.91_transits.csv](TIC-290028359.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 290028359, Gaia DR3 and DR4 6802897763556738560, 2MASS J21151700-2540004, WISE J211517.01-254000.5, APASS 13843057.
- Alternate spellings: TIC-290028359, TIC290028359.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
