# TIC 9159124.91: a statistically validated planet, 2.8 Earth radii, 6.3762 days

> Updated on 2026-12-31: corrected who listed the signal first.

TIC 9159124.91 is a statistically validated planet around TIC 9159124, 181 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 9159124.91 | 6.37623 | 2.76 | 1.4 % | 0.44 % | 0.23 % | validated |

![Folded light and single transits of TIC 9159124.91, period 6.37623 days](TIC-9159124.91_transit.svg)

## Who found it

- In the lists I searched, TIC 9159124.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-14.

A search of 51 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 9 repeating dips of TIC 9159124.91 every 6.37623 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.23 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- One external automated catalogue flagged a signal here as doubtful without settling it.

## What others doubted, and what I found

- TIC 9159124.91, [Patil (2026)](https://zenodo.org/records/25014343): their search cut it for odd-even differences, varying and excessive depth, and one dominant transit.
- TIC 9159124.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): a neighbouring star is close enough to be the source of the dip.
- TIC 9159124.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their check found no signal in new data and a 2.37-sigma shift in light centre.
- TIC 9159124.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the odds of a false alarm came out above the limit.
- TIC 9159124.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their summary table lists no signal in new data and a 2.38 offset.
- TIC 9159124.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their table lists a 2 per cent false-positive chance and a nearby star.
- TIC 9159124.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their table lists a neighbouring star 52.5 arcseconds away.
- TIC 9159124.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their automated check gave a false-positive chance of 1.97 per cent.
- What I measure for TIC 9159124.91: false-positive probability 0.23 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 10.1 sigma (`fpp_91.json`). All rules hold, also those for the source of the light, the strength of the signal and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-9159124.json](TIC-9159124.json).
- Public light-curve file list: [TIC-9159124_light-curve-files.csv](TIC-9159124_light-curve-files.csv).
- Folded light and transit tables: [TIC-9159124.91_transit_folded_light.csv](TIC-9159124.91_transit_folded_light.csv) (the numbers of the picture), [TIC-9159124.91_folded-light.csv](TIC-9159124.91_folded-light.csv), [TIC-9159124.91_transits.csv](TIC-9159124.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 9159124, Gaia DR3 and DR4 2382316727280931968, 2MASS J23265584-2246320, WISE J232655.87-224632.1, APASS 12485034.
- Alternate spellings: TIC-9159124, TIC9159124.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
