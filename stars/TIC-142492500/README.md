# TIC 142492500.91: a statistically validated planet, 1.6 Earth radii, 6.3853 days

> Updated on 2026-12-31: corrected what a score of Lafarga et al. (2026) means; I had misread it.

TIC 142492500.91 is a statistically validated planet around TIC 142492500, 120 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 142492500.91 | 6.38525 | 1.56 | 5.5 % | 1.6 % | 0.81 % | validated |

![Folded light and single transits of TIC 142492500.91, period 6.38525 days](TIC-142492500.91_transit.svg)

## Who found it

- In the lists I searched, TIC 142492500.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.

A search of 48 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 26 repeating dips of TIC 142492500.91 every 6.38525 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.81 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (5.5 %); Gaia's limits on unseen companions bring it down.
- TIC 142492500.91 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- TIC 142492500.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 142492500.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the signal is weak, and the centre of the light lies a few arcseconds away.
- TIC 142492500.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their automated check found zero signal strength above the noise.
- TIC 142492500.91, [Lafarga et al. (2026)](https://zenodo.org/records/19661443): their table has the star only at another period, 11.13 days, with a score of 0.91 on a scale where 1 means a planet and 0 a false positive of the kind they did not simulate.
- What I measure for TIC 142492500.91: false-positive probability 0.81 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 8.7 sigma (`fpp_91.json`). All rules hold, also those for the source of the light, the strength of the signal, the period and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-142492500.json](TIC-142492500.json).
- Public light-curve file list: [TIC-142492500_light-curve-files.csv](TIC-142492500_light-curve-files.csv).
- Folded light and transit tables: [TIC-142492500.91_transit_folded_light.csv](TIC-142492500.91_transit_folded_light.csv) (the numbers of the picture), [TIC-142492500.91_folded-light.csv](TIC-142492500.91_folded-light.csv), [TIC-142492500.91_transits.csv](TIC-142492500.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 142492500, Gaia DR3 and DR4 1078245389267641856, 2MASS J10492083+7351321, WISE J104920.73+735131.7, APASS 60253077.
- Alternate spellings: TIC-142492500, TIC142492500.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
