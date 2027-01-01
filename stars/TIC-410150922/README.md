# WITHDRAWN: TIC 410150922.91: validation withdrawn, 2.4 Earth radii, 17.9346 days

> **TIC 410150922.91 was withdrawn on 2026-12-31.** A more precise search found a second dip outside the transits. Noise alone makes one this strong in only 1 of 828 searches (29 of 24000), so the dip is probably real. A planet passes only if noise makes such a dip in at least 1 of 370 searches (0.27 percent, 3 sigma). A real second dip can mean two stars instead of a planet, so I no longer call TIC 410150922.91 validated. The earlier, coarser search gave 1 in 28, which passed. I cannot tell whether the star is a pair. The signal stays a candidate. The earlier record stays below and nothing was deleted.

I have withdrawn the earlier statistical validation for TIC 410150922, 172 parsecs away, from the Transiting Exoplanet Survey Satellite (TESS); this page keeps the record.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 410150922.91 | 17.93462 | 2.41 | 2.9 % | 1 % | 0.5 % | withdrawn |

![Folded light and single transits of TIC 410150922.91, period 17.93462 days](TIC-410150922.91_transit.svg)

## Who found it

- In the lists I searched, TIC 410150922.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-14.

A search of 42 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it was previously validated

- Public TESS light curves show 11 repeating dips of TIC 410150922.91 every 17.93462 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.5 percent. All 24 validation rules passed before withdrawal ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. The earlier validation rested on statistics, not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- One external automated catalogue flagged a signal here as doubtful without settling it.

## What others doubted, and what I found

- TIC 410150922.91, [Patil (2026)](https://zenodo.org/records/25014343): their search cut it for a low signal-to-noise ratio of 8.46.
- TIC 410150922.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 410150922.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the odds of a false alarm came out above the limit.
- TIC 410150922.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in the light taken every two minutes the signal is weak.
- What I measure for TIC 410150922.91: false-positive probability 0.5 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 11.4 sigma (`fpp_91.json`). All rules hold, also those for the source of the light, the strength of the signal and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-410150922.json](TIC-410150922.json).
- Public light-curve file list: [TIC-410150922_light-curve-files.csv](TIC-410150922_light-curve-files.csv).
- Folded light and transit tables: [TIC-410150922.91_transit_folded_light.csv](TIC-410150922.91_transit_folded_light.csv) (the numbers of the picture), [TIC-410150922.91_folded-light.csv](TIC-410150922.91_folded-light.csv), [TIC-410150922.91_transits.csv](TIC-410150922.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 410150922, Gaia DR3 and DR4 6384274546824804352, 2MASS J22401203-7012216, WISE J224012.05-701221.8, WISE J224012.06-701221.9.
- Alternate spellings: TIC-410150922, TIC410150922.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
