# TOI-2289.91: a statistically validated planet, 2.2 Earth radii, 14.6780 days (TIC 82452140)

> Updated on 2026-12-30: corrected who first listed the signal.

> Updated on 2026-12-31: says in the noise rule that the signal came from my own search.

> Updated on 2026-12-31: wrote down that the star is listed in a wide pair.

> Updated on 2027-01-01: corrected who first listed the signal.

TOI-2289.91 is a statistically validated planet around TOI-2289 (TIC 82452140), 140 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-2289.91 | 14.67798 | 2.25 | 3.6 % | 1.1 % | 0.54 % | validated |

![Folded light and single transits of TOI-2289.91, period 14.67798 days](TOI-2289.91_transit.svg)

## Who found it

- In the lists I searched, TOI-2289.91 was first listed by the Bayesian Exoplanets catalogue on 2026-05-20, and as a planet candidate by Barbaste on 2026-11-07 in Zenodo record 24033274.

A search of 50 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 9 repeating dips of TOI-2289.91 every 14.67798 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.54 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (3.6 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-2289.91, [Brown (2026)](https://zenodo.org/records/23297362): the signal stays below the limit of their search, and some dips fall where the telescope was disturbed.
- TOI-2289.91, [Claybrook (2026)](https://zenodo.org/records/25648885): the odds of a false alarm came out above the limit.
- TOI-2289.91, [Zenodo record 14906878](https://zenodo.org/records/14906878), [Behmard et al. (2022)](https://ui.adsabs.harvard.edu/abs/2022AJ....163..160B), [Michel and Mugrauer (2023)](https://ui.adsabs.harvard.edu/abs/2023AN....34430055M), [Christian et al. (2022)](https://ui.adsabs.harvard.edu/abs/2022AJ....163..207C): a second star moves with this one and shares its TESS pixel.
- TOI-2289.91, [Barbaste (2026)](https://zenodo.org/records/24033274): a false alarm has a chance of about 1.2 per cent, too high for them to call it a planet.
- TOI-2289.91, [Barbaste (2026)](https://zenodo.org/records/24033274): the depth differs slightly from one transit to the next.
- TOI-2289.91, [Claybrook (2026)](https://zenodo.org/records/25648885): their pixel test points to a neighbouring star.
- TOI-2289.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- What I measure for TOI-2289.91: false-positive probability 0.54 percent, nearby false-positive probability 3.1e-05 percent, on-target probability 0.9994, signal-to-noise 8.6 sigma (`fpp_91.json`). All rules hold, also those for the source of the light, the strength of the signal and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-2289_TIC-82452140.json](TOI-2289_TIC-82452140.json).
- Public light-curve file list: [TOI-2289_TIC-82452140_light-curve-files.csv](TOI-2289_TIC-82452140_light-curve-files.csv).
- Folded light and transit tables: [TOI-2289.91_transit_folded_light.csv](TOI-2289.91_transit_folded_light.csv) (the numbers of the picture), [TOI-2289.91_folded-light.csv](TOI-2289.91_folded-light.csv), [TOI-2289.91_transits.csv](TOI-2289.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-2289, TIC 82452140, Gaia DR3 and DR4 1353631412319001600, 2MASS J17002341+3943475, WISE J170023.41+394348.5.
- Alternate spellings: TOI2289, TIC-82452140, TIC82452140.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 6, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
