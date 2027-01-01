# TOI-7692.01: a statistically validated planet, 2.4 Earth radii, 19.6870 days (TIC 207463446)

TOI-7692.01 is a statistically validated planet around TOI-7692 (TIC 207463446), 231 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-7692.01 | 19.68704 | 2.45 | 4.1 % | 1.8 % | 0.93 % | validated |

![Folded light and single transits of TOI-7692.01, period 19.68704 days](TOI-7692.01_transit.svg)

## Who found it

- In the lists I searched, TOI-7692.01 was first listed by TESS project on 2026-03-05.

A search of 49 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 28 repeating dips of TOI-7692.01 every 19.68704 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.93 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (4.1 %); Gaia's limits on unseen companions bring it down.
- TOI-7692.01 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- TOI-7692.01, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/): the signal is weak, and odd and even transits may differ in depth.
- TOI-7692.01, [Collier and Derfer (2026)](https://auto-fpp.com/): odd and even transits seemed unequally deep.
- TOI-7692.01, [Machine-learned rankings of open TESS candidates](https://zenodo.org/records/25532749): the score for a planet is low or unsure.
- TOI-7692.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): the dip is too weak in the slow images to say which star it comes from.
- TOI-7692.01, [TESS candidates and Gaia's eclipsing pairs](https://zenodo.org/records/24857121): a word in the note on ExoFOP hints at two stars.
- TOI-7692.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-7692.01: false-positive probability 0.93 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 12.0 sigma (`fpp_01.json`). All rules hold, also those for odd and even transits, the source of the light, the strength of the signal and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-7692_TIC-207463446.json](TOI-7692_TIC-207463446.json).
- Public light-curve file list: [TOI-7692_TIC-207463446_light-curve-files.csv](TOI-7692_TIC-207463446_light-curve-files.csv).
- Folded light and transit tables: [TOI-7692.01_transit_folded_light.csv](TOI-7692.01_transit_folded_light.csv) (the numbers of the picture), [TOI-7692.01_folded-light.csv](TOI-7692.01_folded-light.csv), [TOI-7692.01_transits.csv](TOI-7692.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-7692, TIC 207463446, Gaia DR3 and DR4 1623952771278505088, 2MASS J16210009+5911091, WISE J162100.08+591109.0.
- Alternate spellings: TOI7692, TIC-207463446, TIC207463446.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
