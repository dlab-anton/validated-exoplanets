# TOI-7952.01: a statistically validated planet, 4.3 Earth radii, 23.8843 days (TIC 128703021)

TOI-7952.01 is a statistically validated planet around TOI-7952 (TIC 128703021), 34 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-7952.01 | 23.88435 | 4.27 | 0.05 % | 0.0052 % | 0.013 % | validated |

![Folded light and single transits of TOI-7952.01, period 23.88435 days](TOI-7952.01_transit.svg)

## Who found it

- In the lists I searched, TOI-7952.01 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user eisner on 2020-03-06.

A search of 44 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO and Gemini did not answer on 2026-12-28.

## Why it passes as a planet

- Public TESS light curves show 4 repeating dips of TOI-7952.01 every 23.88435 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.013 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- TOI-7952.01, [ExoMiner++ 2.0](https://zenodo.org/records/18355195): the score for a planet is low or unsure.
- TOI-7952.01, [Claybrook (2026)](https://zenodo.org/records/25737370): their automated pixel test places the transit source away from the star.
- TOI-7952.01, [The TESS mission's own search](https://archive.stsci.edu/tess/bulk_downloads/bulk_downloads_tce.html): the centre of the light seemed to move away from the star.
- TOI-7952.01, [The page of the star on ExoFOP](https://exofop.ipac.caltech.edu/tess/target.php?id=128703021): an odd transit in sector 38 appeared about 30 per cent shallower.
- What I measure for TOI-7952.01: false-positive probability 0.013 percent, nearby false-positive probability 8.7e-93 percent, on-target probability 1.0000, signal-to-noise 36.7 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-7952_TIC-128703021.json](TOI-7952_TIC-128703021.json).
- Public light-curve file list: [TOI-7952_TIC-128703021_light-curve-files.csv](TOI-7952_TIC-128703021_light-curve-files.csv).
- Folded light and transit tables: [TOI-7952.01_transit_folded_light.csv](TOI-7952.01_transit_folded_light.csv) (the numbers of the picture), [TOI-7952.01_folded-light.csv](TOI-7952.01_folded-light.csv), [TOI-7952.01_transits.csv](TOI-7952.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-7952, HD 128582, HIP 71639, TIC 128703021, Gaia DR3 and DR4 6098070987224611840.
- Alternate spellings: TOI7952, HD-128582, HD128582, HIP-71639, HIP71639, TIC-128703021.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
