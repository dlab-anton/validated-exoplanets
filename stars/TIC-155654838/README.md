# TIC 155654838.91: a statistically validated planet, 2.4 Earth radii, 25.6577 days

> Updated on 2026-12-31: corrected who listed the signal first.

TIC 155654838.91 is a statistically validated planet around TIC 155654838, 140 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 155654838.91 | 25.65769 | 2.41 | 1.9 % | 0.54 % | 0.3 % | validated |

![Folded light and single transits of TIC 155654838.91, period 25.65769 days](TIC-155654838.91_transit.svg)

## Who found it

- In the lists I searched, TIC 155654838.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.

A search of 48 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 10 repeating dips of TIC 155654838.91 every 25.65769 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.3 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (1.9 %); Gaia's limits on unseen companions bring it down.
- One external automated catalogue flagged a signal here as doubtful without settling it.

## What others doubted, and what I found

- TIC 155654838.91, [Patil (2026)](https://zenodo.org/records/25014343): their automated light-curve check failed, flagging harmonic patterns and a non-unique dip.
- TIC 155654838.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 155654838.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their sector check gave a poor fit of 2.29 with zero signal in new data.
- TIC 155654838.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the odds of a false alarm came out above the limit.
- TIC 155654838.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): one noisy single transit looked shallower at 223.2 plus or minus 195.6 parts per million.
- TIC 155654838.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in one sector an automated row showed a very large light-centre shift of 56.469.
- TIC 155654838.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): an unlabelled summary notes a neighbouring star 52.6 arcseconds away.
- TIC 155654838.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in the light taken every two minutes the signal is weak.
- TIC 155654838.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): an unlabelled automated row repeats a sector mismatch and an offset of 5.45.
- TIC 155654838.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): an unlabelled measurement row repeats the neighbouring star 52.6 arcseconds away.
- TIC 155654838.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in one sector an automated row showed a large light-centre shift of 12.407.
- What I measure for TIC 155654838.91: false-positive probability 0.3 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 12.6 sigma (`fpp_91.json`). All rules hold, also those for the source of the light, the strength of the signal and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-155654838.json](TIC-155654838.json).
- Public light-curve file list: [TIC-155654838_light-curve-files.csv](TIC-155654838_light-curve-files.csv).
- Folded light and transit tables: [TIC-155654838.91_transit_folded_light.csv](TIC-155654838.91_transit_folded_light.csv) (the numbers of the picture), [TIC-155654838.91_folded-light.csv](TIC-155654838.91_folded-light.csv), [TIC-155654838.91_transits.csv](TIC-155654838.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 155654838, Gaia DR3 and DR4 1715110462838786816, 2MASS J13392641+7820133, WISE J133926.43+782013.8, APASS 60704756.
- Alternate spellings: TIC-155654838, TIC155654838.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
