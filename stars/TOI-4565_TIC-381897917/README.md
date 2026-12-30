# TOI-4565.01: a statistically validated planet, 2.3 Earth radii, 19.7859 days (TIC 381897917)

TOI-4565.01 is a statistically validated planet around TOI-4565 (TIC 381897917), 33 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-4565.01 | 19.78593 | 2.33 | 5.5 % | 0.74 % | 0.6 % | validated |

![Folded light and single transits of TOI-4565.01, period 19.78593 days](TOI-4565.01_transit.svg)

## Who found it

- TOI-4565.01 was first listed by TESS project on 2021-10-28.

A search of 45 public lists and archives on 2026-12-28 found no earlier validation. Full results are in [record/prior.json](record/prior.json). SIMBAD, ESO and Gemini did not answer on 2026-12-28.

## Why it passes as a planet

- Public TESS light curves show 7 repeating dips of TOI-4565.01 every 19.78593 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.6 percent. All 24 validation rules pass ([RULES.md](RULES.md)).

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (5.5 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-4565.01, [Collier and Derfer (2026)](https://auto-fpp.com/): the odds of a false alarm came out above the limit.
- TOI-4565.01, [ExoMiner++](https://zenodo.org/records/15466293): a single-sector signal at 19.30 days is labelled non-transiting by their classifier.
- TOI-4565.01, [Burt et al. (2025)](https://zenodo.org/records/15660705): their note flags a weak signal with uneven odd and even dips at 692.5 days.
- TOI-4565.01, [TESS candidates and Gaia's eclipsing pairs](https://zenodo.org/records/24857121): a pair of stars that eclipse each other lies 75.9 arcseconds away.
- TOI-4565.01, [ad_astra](https://github.com/mariyaholic/ad_astra): an automated check came to no result or did not find the signal again.
- TOI-4565.01, [ad_astra](https://github.com/mariyaholic/ad_astra): their triage closed the signal below its detection limit without testing it.
- TOI-4565.01, [ExoMiner++ 2.0](https://zenodo.org/records/18355195): their classifier gave a moderate score of 0.799 at an earlier alias period.
- What I measure for TOI-4565.01: false-positive probability 0.6 percent, nearby false-positive probability 9e-10 percent, on-target probability 0.9997, signal-to-noise 22.0 sigma (`fpp_01.json`). All rules hold, also those for odd and even transits, the source of the light, the strength of the signal, the period and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/b7498a1f40d5/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-4565_TIC-381897917.json](TOI-4565_TIC-381897917.json).
- Public light-curve file list: [TOI-4565_TIC-381897917_light-curve-files.csv](TOI-4565_TIC-381897917_light-curve-files.csv).
- Folded light and transit tables: [TOI-4565.01_folded-light.csv](TOI-4565.01_folded-light.csv), [TOI-4565.01_transits.csv](TOI-4565.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/b7498a1f40d5/src/astronomy/again.py) (`python3 ../../programs/b7498a1f40d5/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/b7498a1f40d5/src/astronomy/twice.py --odds .` (or [twice](../../programs/b7498a1f40d5/tools/twice)).
- Star identifiers: TOI-4565, TIC 381897917, Gaia DR3 and DR4 6707338142848692096, 2MASS J18002587-4828229, APASS 24242075.
- Alternate spellings: TOI4565, TIC-381897917, TIC381897917.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2026-12-30: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
