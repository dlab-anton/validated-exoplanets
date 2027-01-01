# TIC 137499615.92: a statistically validated planet, 1.5 Earth radii, 0.9919 days

TIC 137499615.92 is a statistically validated planet around TIC 137499615, 90 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 137499615.92 | 0.99191 | 1.54 | 6 % | 1.2 % | 0.67 % | validated |

![Folded light and single transits of TIC 137499615.92, period 0.99191 days](TIC-137499615.92_transit.svg)

## Who found it

- In the lists I searched, TIC 137499615.92 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.

A search of 48 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 164 repeating dips of TIC 137499615.92 every 0.99191 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.67 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (6 % and 0.92 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TIC 137499615.92, [Patil (2026)](https://zenodo.org/records/25014343): their list labels it weak, with a false-positive chance of 8 per cent.
- TIC 137499615.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 137499615.92, [Faschian (2026)](https://arxiv.org/abs/2612.26493): the odds of a false alarm lie above the limit, and the signal is weak.
- TIC 137499615.92, [Tannenbaum Media (2026)](https://exofop.ipac.caltech.edu/tess/edit_obsnotes.php?id=137499615): their note reports an unexplained 12 arcsecond offset in the pixel images.
- TIC 137499615.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their test did not average the 10-minute folded data into phase bins as intended.
- What I measure for TIC 137499615.92: false-positive probability 0.67 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 13.2 sigma (`fpp_92.json`). All rules hold, also those for the source of the light, the strength of the signal and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-137499615.json](TIC-137499615.json).
- Public light-curve file list: [TIC-137499615_light-curve-files.csv](TIC-137499615_light-curve-files.csv).
- Folded light and transit tables: [TIC-137499615.92_transit_folded_light.csv](TIC-137499615.92_transit_folded_light.csv) (the numbers of the picture), [TIC-137499615.92_folded-light.csv](TIC-137499615.92_folded-light.csv), [TIC-137499615.92_transits.csv](TIC-137499615.92_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 137499615, Gaia DR3 and DR4 1137982474480568320, 2MASS J08491658+7837195, WISE J084916.54+783719.6, APASS 60876285.
- Alternate spellings: TIC-137499615, TIC137499615.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
