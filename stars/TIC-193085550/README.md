# TIC 193085550.91: a statistically validated planet, 2.1 Earth radii, 2.5091 days

TIC 193085550.91 is a statistically validated planet around TIC 193085550, 199 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 193085550.91 | 2.50909 | 2.10 | 4 % | 1.4 % | 0.74 % | validated |

![Folded light and single transits of TIC 193085550.91, period 2.50909 days](TIC-193085550.91_transit.svg)

## Who found it

- TIC 193085550.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.

A search of 49 public lists and archives on 2026-12-30 found no earlier validation. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 57 repeating dips of TIC 193085550.91 every 2.50909 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.74 percent. All 24 validation rules pass ([RULES.md](RULES.md)).

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (4 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TIC 193085550.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): a neighbouring star is close enough to be the source of the dip.
- TIC 193085550.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- What I measure for TIC 193085550.91: false-positive probability 0.74 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 12.9 sigma (`fpp_91.json`). All rules hold, also those for the source of the light.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/bfd289b3a63a/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-193085550.json](TIC-193085550.json).
- Public light-curve file list: [TIC-193085550_light-curve-files.csv](TIC-193085550_light-curve-files.csv).
- Folded light and transit tables: [TIC-193085550.91_folded-light.csv](TIC-193085550.91_folded-light.csv), [TIC-193085550.91_transits.csv](TIC-193085550.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/bfd289b3a63a/src/astronomy/again.py) (`python3 ../../programs/bfd289b3a63a/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/bfd289b3a63a/src/astronomy/twice.py --odds .` (or [twice](../../programs/bfd289b3a63a/tools/twice)).
- Star identifiers: TIC 193085550, Gaia DR3 and DR4 5467724029028493184, 2MASS J10261070-2851323, WISE J102610.67-285132.4, TYC 6631-00436-1.
- Alternate spellings: TIC-193085550, TIC193085550.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2026-12-30: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
