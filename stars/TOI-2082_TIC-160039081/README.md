# TOI-2082.01: a statistically validated planet, 2.6 Earth radii, 30.2005 days (TIC 160039081)

> Updated on 2026-12-30: corrected who first listed the signal.

> Updated on 2026-12-31: corrected what other works say about the signal.

TOI-2082.01 is a statistically validated planet around TOI-2082 (TIC 160039081), 64 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-2082.01 | 30.20051 | 2.62 | 0.89 % | 0.19 % | 0.16 % | validated |

![Folded light and single transits of TOI-2082.01, period 30.20051 days](TOI-2082.01_transit.svg)

## Who found it

- In the lists I searched, TOI-2082.01 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user eisner on 2020-01-24.

A search of 49 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 7 repeating dips of TOI-2082.01 every 30.20051 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images rule out 2 of 6 nearby stars as the source of the dip. The false-positive probability counts the others.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.16 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- TOI-2082.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): a neighbouring star is close enough to be the source of the dip.
- TOI-2082.01, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/): two sectors of TESS are badly disturbed.
- TOI-2082.01, [The TESS mission's own search](https://archive.stsci.edu/tess/bulk_downloads/bulk_downloads_tce.html): the centre of the light seemed to move away from the star.
- TOI-2082.01, [Guerrero et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021ApJS..254...39G): the centre of the light seemed to move, perhaps because the star is bright, and the period was open.
- TOI-2082.01, [Collier and Derfer (2026)](https://auto-fpp.com/): their table counts one unresolved companion star.
- What I measure for TOI-2082.01: false-positive probability 0.16 percent, nearby false-positive probability 0.00035 percent, on-target probability 0.6685, signal-to-noise 26.4 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the period.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-2082_TIC-160039081.json](TOI-2082_TIC-160039081.json).
- Public light-curve file list: [TOI-2082_TIC-160039081_light-curve-files.csv](TOI-2082_TIC-160039081_light-curve-files.csv).
- Folded light and transit tables: [TOI-2082.01_transit_folded_light.csv](TOI-2082.01_transit_folded_light.csv) (the numbers of the picture), [TOI-2082.01_folded-light.csv](TOI-2082.01_folded-light.csv), [TOI-2082.01_transits.csv](TOI-2082.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-2082, HD 145046, HIP 78892, TIC 160039081, Gaia DR3 1428824435561182208.
- Alternate spellings: TOI2082, HD-145046, HD145046, HIP-78892, HIP78892, TIC-160039081.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
