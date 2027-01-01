# WITHDRAWN: TIC 231080232.01: validation withdrawn, 2.1 Earth radii, 12.5542 days

> **TIC 231080232.01 was withdrawn on 2026-12-31.** A more precise search found a second dip outside the transits. Noise alone makes one this strong in only 1 of 433 searches (554 of 240000), so the dip is probably real. A planet passes only if noise makes such a dip in at least 1 of 370 searches (0.27 percent, 3 sigma). A real second dip can mean two stars instead of a planet, so I no longer call TIC 231080232.01 validated. The earlier, coarser search gave 1 in 250, which passed. I cannot tell whether the star is a pair. The signal stays a candidate. The earlier record stays below and nothing was deleted.

I have withdrawn the earlier statistical validation for TIC 231080232, 124 parsecs away, from the Transiting Exoplanet Survey Satellite (TESS); this page keeps the record.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 231080232.01 | 12.55422 | 2.12 | 3.5 % | 0.92 % | 0.53 % | withdrawn |

![Folded light and single transits of TIC 231080232.01, period 12.55422 days](TIC-231080232.01_transit.svg)

## Who found it

- In the lists I searched, TIC 231080232.01 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user eschen on 2023-08-30.

A search of 40 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO and Gemini did not answer on 2026-12-28. AI readers also checked 14 earlier works for this signal, notably [github:antimatter543/oddball-worlds](https://github.com/Antimatter543/oddball-worlds/blob/8a265377164074493b6e8e7104b6ea4698488bc8/spikes/mdwarf_stack/vetting/analyze_all_frozen.txt), [Lafarga et al. 2026 (zenodo:19661442)](https://zenodo.org/records/19661443), and found no prior validation.

## Why it was previously validated

- Public TESS light curves show 77 repeating dips of TIC 231080232.01 every 12.55422 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.53 percent. All 24 validation rules passed before withdrawal ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Kunimoto et al. (2025, doi:10.3847/1538-3881/ae070a, Table 4) computed a chance of 0.0373 for TIC 231080232.01 with public TRICERATOPS; this result adds Gaia's limits on companions.
- The Extrasolar Planets Encyclopaedia lists TIC 231080232 b in its planet table. The paper it cites (Eschen & Kunimoto 2024, arXiv:2406.06688, Section 2.6) does not claim a validation.

## What is not established

- I did not measure a mass. The earlier validation rested on statistics, not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- For TIC 231080232.01, [github:eumemic/exoplanets](https://github.com/eumemic/exoplanets/blob/e2eee928fd62/results_public/all_signals_faint_t2.csv.gz#L127901) (2026-11-04) noted: period close to a simple fraction of the star's suspected rotation period, so not vetted. I measure 77 transits, depth 1460 parts per million, signal-to-noise 14.9 sigma, false-positive probability 0.53 percent (`planet_01.json; fpp_01.json; bulk.json; r4_targets.csv`). This answers it.
- For TIC 231080232.01, [github:antimatter543/oddball-worlds](https://github.com/Antimatter543/oddball-worlds/blob/8a265377164074493b6e8e7104b6ea4698488bc8/spikes/mdwarf_stack/vetting/analyze_all_frozen.txt) (2026-12-05) noted: the dip lay more than one pixel from the star in the one strong epoch. I measure on-target probability 0.9998, nearby false-positive probability 0 (`planet_01.json`). This answers it.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-231080232.json](TIC-231080232.json).
- Public light-curve file list: [TIC-231080232_light-curve-files.csv](TIC-231080232_light-curve-files.csv).
- Folded light and transit tables: [TIC-231080232.01_transit_folded_light.csv](TIC-231080232.01_transit_folded_light.csv) (the numbers of the picture), [TIC-231080232.01_folded-light.csv](TIC-231080232.01_folded-light.csv), [TIC-231080232.01_transits.csv](TIC-231080232.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 231080232, Gaia DR3 and DR4 4656056367787670912, 2MASS J04320443-6852580, WISE J043204.64-685256.1, APASS 33092562.
- Alternate spellings: TIC-231080232, TIC231080232.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
