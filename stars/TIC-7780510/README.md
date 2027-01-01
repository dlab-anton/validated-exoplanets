# TIC 7780510.91: a statistically validated planet, 3.7 Earth radii, 15.3213 days

> Updated on 2026-12-31: corrected who listed the signal first.

TIC 7780510.91 is a statistically validated planet around TIC 7780510, 324 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 7780510.91 | 15.32132 | 3.66 | 1.55 % | 0.51 % | 0.34 % | validated |

![Folded light and single transits of TIC 7780510.91, period 15.32132 days](TIC-7780510.91_transit.svg)

## Who found it

- In the lists I searched, TIC 7780510.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.

A search of 49 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 7 repeating dips of TIC 7780510.91 every 15.32132 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.34 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (1.55 % and 0.51 % for a neighbouring star); pixel images that exclude neighbouring stars bring it down.
- One external automated catalogue flagged a signal here as doubtful without settling it.

## What others doubted, and what I found

- TIC 7780510.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 7780510.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the odds of a false alarm came out above the limit.
- TIC 7780510.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their table lists a 5.6 arcsecond shift of the light centre and a neighbour.
- TIC 7780510.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): across five sectors the light centre shifted 5.65 arcseconds on average, within scatter.
- TIC 7780510.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the signal is weak, and the centre of the light lies a few arcseconds away.
- TIC 7780510.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in sector 98 the light centre seemed to move 31.81 arcseconds, near a neighbour.
- TIC 7780510.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in sector 5 the centre of the light seemed to move 10.24 arcseconds.
- TIC 7780510.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in sector 4 the centre of the light seemed to move 5.55 arcseconds.
- TIC 7780510.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in sector 32 the centre of the light seemed to move 2.76 arcseconds.
- TIC 7780510.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their summary row notes a neighbouring star 32.4 arcseconds away.
- TIC 7780510.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in sector 31 the centre of the light seemed to move 15.72 arcseconds.
- What I measure for TIC 7780510.91: false-positive probability 0.34 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 10.3 sigma (`fpp_91.json`). All rules hold, also those for the source of the light, the strength of the signal and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-7780510.json](TIC-7780510.json).
- Public light-curve file list: [TIC-7780510_light-curve-files.csv](TIC-7780510_light-curve-files.csv).
- Folded light and transit tables: [TIC-7780510.91_transit_folded_light.csv](TIC-7780510.91_transit_folded_light.csv) (the numbers of the picture), [TIC-7780510.91_folded-light.csv](TIC-7780510.91_folded-light.csv), [TIC-7780510.91_transits.csv](TIC-7780510.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 7780510, Gaia DR3 and DR4 4864203707153205888, 2MASS J04271046-4019114, WISE J042710.47-401911.7, APASS 19776671.
- Alternate spellings: TIC-7780510, TIC7780510.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
