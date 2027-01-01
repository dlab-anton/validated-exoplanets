# TIC 47325716.91: a statistically validated planet, 4.1 Earth radii, 8.5974 days

TIC 47325716.91 is a statistically validated planet around TIC 47325716, 332 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 47325716.91 | 8.59738 | 4.07 | 5.4 % | 1 % | 0.64 % | validated |

![Folded light and single transits of TIC 47325716.91, period 8.59738 days](TIC-47325716.91_transit.svg)

## Who found it

- In the lists I searched, TIC 47325716.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.

A search of 51 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 6 repeating dips of TIC 47325716.91 every 8.59738 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.64 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (5.4 % and 3.5 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- One external automated catalogue flagged a signal here as doubtful without settling it.

## What others doubted, and what I found

- TIC 47325716.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): a neighbouring star is close enough to be the source of the dip.
- TIC 47325716.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 47325716.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the odds of a false alarm came out above the limit.
- TIC 47325716.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in sector 44 their measurement suggested an offset in the centre of the light.
- TIC 47325716.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): one of their estimates put the chance of a false alarm at 5.09 per cent.
- TIC 47325716.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in sector 45 their measurement suggested an offset in the centre of the light.
- TIC 47325716.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their combined measurements showed a light centre offset of 1.16 arcseconds.
- What I measure for TIC 47325716.91: false-positive probability 0.64 percent, nearby false-positive probability 0 percent, on-target probability 0.9997, signal-to-noise 9.8 sigma (`fpp_91.json`). All rules hold, also those for the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-47325716.json](TIC-47325716.json).
- Public light-curve file list: [TIC-47325716_light-curve-files.csv](TIC-47325716_light-curve-files.csv).
- Folded light and transit tables: [TIC-47325716.91_transit_folded_light.csv](TIC-47325716.91_transit_folded_light.csv) (the numbers of the picture), [TIC-47325716.91_folded-light.csv](TIC-47325716.91_folded-light.csv), [TIC-47325716.91_transits.csv](TIC-47325716.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 47325716, Gaia DR3 and DR4 3367129741590002176, 2MASS J07130425+2142229, WISE J071304.24+214222.9, TYC 1358-01054-1.
- Alternate spellings: TIC-47325716, TIC47325716.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
