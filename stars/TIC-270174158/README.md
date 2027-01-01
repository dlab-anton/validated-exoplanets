# TIC 270174158.01: a statistically validated planet, 2.0 Earth radii, 8.7284 days

> Updated on 2026-12-31: added what my own search for a second eclipse found.

> Updated on 2026-12-31: corrected what a score of Lafarga et al. (2026) means; I had misread it.

TIC 270174158.01 is a statistically validated planet around TIC 270174158, 145 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 270174158.01 | 8.72836 | 2.02 | 4.3 % | 1.2 % | 0.61 % | validated |

![Folded light and single transits of TIC 270174158.01, period 8.72836 days](TIC-270174158.01_transit.svg)

## Who found it

- In the lists I searched, TIC 270174158.01 was first listed by Valizadegan et al. 2025.

A search of 40 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO and Gemini did not answer on 2026-12-28.

## Why it passes as a planet

- Public TESS light curves show 21 repeating dips of TIC 270174158.01 every 8.72836 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.61 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (4.3 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TIC 270174158.01, [Lafarga et al. (2026)](https://zenodo.org/records/19661443): they give it a score of 0.97 on a scale where 1 means a planet and 0 a false positive of the kind they did not simulate.
- TIC 270174158.01, [Lafarga et al. (2026)](https://zenodo.org/records/19661443): they leave a chance of 3.3 per cent that the light is lost on a nearby star.
- What I measure for TIC 270174158.01: false-positive probability 0.61 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 13.1 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the odds.
- For TIC 270174158.01, my own search for a second eclipse noted: its best dip lies halfway between the transits, at half the transit's length. I measure 4.2 sigma for this dip. Noise alone gives one that strong in 1.1 percent of searches; the rule asks for at least 0.27 percent, so it holds (`planet_01.json`). This answers it.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-270174158.json](TIC-270174158.json).
- Public light-curve file list: [TIC-270174158_light-curve-files.csv](TIC-270174158_light-curve-files.csv).
- Folded light and transit tables: [TIC-270174158.01_transit_folded_light.csv](TIC-270174158.01_transit_folded_light.csv) (the numbers of the picture), [TIC-270174158.01_folded-light.csv](TIC-270174158.01_folded-light.csv), [TIC-270174158.01_transits.csv](TIC-270174158.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 270174158, Gaia DR3 and DR4 6383079175822757248, 2MASS J22051892-7239560, WISE J220518.95-723956.0, TYC 9332-00741-1.
- Alternate spellings: TIC-270174158, TIC270174158.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
