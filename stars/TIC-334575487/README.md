# TIC 334575487.92: a statistically validated planet, 2.5 Earth radii, 14.2292 days

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2026-12-31: says in the noise rule that the signal came from my own search.

TIC 334575487.92 is a statistically validated planet around TIC 334575487, 184 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 334575487.92 | 14.22919 | 2.49 | 4.8 % | 1 % | 0.64 % | validated |

![Folded light and single transits of TIC 334575487.92, period 14.22919 days](TIC-334575487.92_transit.svg)

## Who found it

- In the lists I searched, TIC 334575487.92 was first listed by bapoliss/exoplanet-candidates on GitHub on 2026-12-30.

A search of 49 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 7 repeating dips of TIC 334575487.92 every 14.22919 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.64 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (4.8 % and 2.5 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TIC 334575487.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their check showed an apparent shift in the light centre in sector 89.
- TIC 334575487.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their check showed an apparent shift in the light centre in sector 8.
- TIC 334575487.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their check showed an apparent shift in the light centre in sector 35.
- TIC 334575487.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their check showed an apparent shift in the light centre in sector 99.
- TIC 334575487.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their check showed an apparent shift in the light centre in sector 62.
- What I measure for TIC 334575487.92: false-positive probability 0.64 percent, nearby false-positive probability 0 percent, on-target probability 0.9999, signal-to-noise 8.7 sigma (`fpp_92.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-334575487.json](TIC-334575487.json).
- Public light-curve file list: [TIC-334575487_light-curve-files.csv](TIC-334575487_light-curve-files.csv).
- Folded light and transit tables: [TIC-334575487.92_transit_folded_light.csv](TIC-334575487.92_transit_folded_light.csv) (the numbers of the picture), [TIC-334575487.92_folded-light.csv](TIC-334575487.92_folded-light.csv), [TIC-334575487.92_transits.csv](TIC-334575487.92_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 334575487, Gaia DR3 and DR4 5683464153316023040, 2MASS J09240842-1502166, WISE J092408.47-150217.3, APASS 8399498.
- Alternate spellings: TIC-334575487, TIC334575487.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
