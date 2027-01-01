# TOI-7060: 2 statistically validated planets, .01 (5.8498 days), .91 (12.6909 days) (TIC 469810663)

> Updated on 2026-12-30: added signal 91.

> Updated on 2026-12-31: corrected what other works say about the signal.

TOI-7060 (TIC 469810663), 191 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-7060.01 | 5.84976 | 2.74 | 1.4 % | 0.46 % | 0.23 % | validated |
| TOI-7060.91 | 12.69090 | 2.85 | 1 % | 0.33 % | 0.15 % | validated |

![Folded light and single transits of TOI-7060.01, period 5.84976 days](TOI-7060.01_transit.svg)

![Folded light and single transits of TOI-7060.91, period 12.69090 days](TOI-7060.91_transit.svg)

## Who found it

- In the lists I searched, TOI-7060.01 was first listed by TESS project on 2024-10-03.
- In the lists I searched, TOI-7060.91 was first listed by the Bayesian Exoplanets catalogue on 2026-05-20.

A search of 41 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, ESO and Gemini did not answer on 2026-12-28.

## Why these pass as planets

- Public TESS light curves show 23 dips of TOI-7060.01 (5.84976 days) and 11 dips of TOI-7060.91 (12.69090 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.23 percent and 0.15 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- TOI-7060.01, [Machine-learned rankings of open TESS candidates](https://zenodo.org/records/25532749): the score for a planet is low or unsure.
- TOI-7060.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): a neighbouring star is close enough to be the source of the dip.
- TOI-7060.01, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/): depth varies with pixels added up, and the centre of light may shift north.
- TOI-7060.01, [Collier and Derfer (2026)](https://auto-fpp.com/): their automated fit of the dip did not settle.
- What I measure for TOI-7060.01: false-positive probability 0.23 percent, nearby false-positive probability 6.5e-06 percent, on-target probability 0.9999, signal-to-noise 12.5 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the odds.
- TOI-7060.91, [Brown (2026)](https://zenodo.org/records/23297362): the signal stays below the limit of their search, and some dips fall where the telescope was disturbed.
- TOI-7060.91, [Zacharopoulos (2026)](https://zenodo.org/records/25397828): their summary notes an earlier study set the 12.69-day signal aside as below threshold.
- TOI-7060.91, [Zacharopoulos (2026)](https://zenodo.org/records/25397828): their blind search did not independently recover the 12.69-day period.
- TOI-7060.91, [Zacharopoulos (2026)](https://zenodo.org/records/25397827): withheld candidate status: 1.5% false-positive odds without sharp imaging, blind-search miss, shallower depth, flagged neighbour.
- TOI-7060.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): a neighbouring star is close enough to be the source of the dip.
- What I measure for TOI-7060.91: false-positive probability 0.15 percent, nearby false-positive probability 0 percent, on-target probability 0.9992, signal-to-noise 9.8 sigma (`fpp_91.json`). All rules hold, also those for the source of the light, the strength of the signal, the period and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-7060_TIC-469810663.json](TOI-7060_TIC-469810663.json).
- Public light-curve file list: [TOI-7060_TIC-469810663_light-curve-files.csv](TOI-7060_TIC-469810663_light-curve-files.csv).
- Folded light and transit tables: [TOI-7060.01_transit_folded_light.csv](TOI-7060.01_transit_folded_light.csv) (the numbers of the picture), [TOI-7060.01_folded-light.csv](TOI-7060.01_folded-light.csv), [TOI-7060.01_transits.csv](TOI-7060.01_transits.csv), [TOI-7060.91_transit_folded_light.csv](TOI-7060.91_transit_folded_light.csv) (the numbers of the picture), [TOI-7060.91_folded-light.csv](TOI-7060.91_folded-light.csv), [TOI-7060.91_transits.csv](TOI-7060.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-7060, TIC 469810663, Gaia DR3 and DR4 6422154857002439168, 2MASS J20001141-7158007, WISE J200011.34-715800.7.
- Alternate spellings: TOI7060, TIC-469810663, TIC469810663.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
