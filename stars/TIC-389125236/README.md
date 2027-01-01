# TIC 389125236.91: a statistically validated planet, 3.1 Earth radii, 13.7493 days

TIC 389125236.91 is a statistically validated planet around TIC 389125236, 220 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 389125236.91 | 13.74928 | 3.07 | 1.1 % | 0.41 % | 0.22 % | validated |

![Folded light and single transits of TIC 389125236.91, period 13.74928 days](TIC-389125236.91_transit.svg)

## Who found it

- In the lists I searched, TIC 389125236.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.

A search of 43 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 11 repeating dips of TIC 389125236.91 every 13.74928 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.22 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- TIC 389125236.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 389125236.91, [an earlier catalogue](https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=III/283/ravedr6): their catalogue gave the two-star classification a weight of 10.3 per cent.
- What I measure for TIC 389125236.91: false-positive probability 0.22 percent, nearby false-positive probability 0 percent, on-target probability 0.9992, signal-to-noise 13.0 sigma (`fpp_91.json`). All rules hold, also those for the source of the light.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-389125236.json](TIC-389125236.json).
- Public light-curve file list: [TIC-389125236_light-curve-files.csv](TIC-389125236_light-curve-files.csv).
- Folded light and transit tables: [TIC-389125236.91_transit_folded_light.csv](TIC-389125236.91_transit_folded_light.csv) (the numbers of the picture), [TIC-389125236.91_folded-light.csv](TIC-389125236.91_folded-light.csv), [TIC-389125236.91_transits.csv](TIC-389125236.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 389125236, Gaia DR3 and DR4 6383166032945526144, 2MASS J22145485-7152400, WISE J221454.95-715240.7, TYC 9332-00514-1.
- Alternate spellings: TIC-389125236, TIC389125236.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
