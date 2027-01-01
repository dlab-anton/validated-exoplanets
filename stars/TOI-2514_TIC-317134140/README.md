# TOI-2514: 2 statistically validated planets, .01 (6.4039 days), .91 (0.5719 days) (TIC 317134140)

> Updated on 2026-12-30: added signal 91.

> Updated on 2026-12-31: says in the noise rule that the signal came from my own search.

> Updated on 2026-12-31: removed a remark that the scores of Lafarga et al. (2026) do not support.

TOI-2514 (TIC 317134140), 172 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-2514.01 | 6.40390 | 2.30 | 4.2 % | 0.9 % | 0.45 % | validated |
| TOI-2514.91 | 0.57186 | 1.35 | 6.8 % | 1.8 % | 0.9 % | validated |

![Folded light and single transits of TOI-2514.01, period 6.40390 days](TOI-2514.01_transit.svg)

![Folded light and single transits of TOI-2514.91, period 0.57186 days](TOI-2514.91_transit.svg)

## Who found it

- In the lists I searched, TOI-2514.01 was first listed by TESS project on 2021-03-02.
- In the lists I searched, TOI-2514.91 was first listed by the Bayesian Exoplanets catalogue on 2026-09-24.

A search of 49 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, DACE and Gemini did not answer on 2026-12-29.

## Why these pass as planets

- Public TESS light curves show 18 dips of TOI-2514.01 (6.40390 days) and 295 dips of TOI-2514.91 (0.57186 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.45 percent and 0.9 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .01: with public TRICERATOPS alone it would not pass (4.2 % and 1.3 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- For .91: with public TRICERATOPS alone it would not pass (6.8 % and 1.6 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- TOI-2514.91 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- TOI-2514.01, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): odd and even transits seemed unequally deep.
- TOI-2514.01, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/): the signal is weak.
- TOI-2514.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- TOI-2514.01, [Lafarga et al. (2026)](https://zenodo.org/records/19661443): they give it a score of 0.90 on a scale where 1 means a planet and 0 a false positive of the kind they did not simulate.
- What I measure for TOI-2514.01: false-positive probability 0.45 percent, nearby false-positive probability 0 percent, on-target probability 0.9999, signal-to-noise 10.5 sigma (`fpp_01.json`). All rules hold, also those for odd and even transits, the strength of the signal and the odds.
- TOI-2514.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): odd and even transits seemed unequally deep.
- TOI-2514.91, [Brown (2026)](https://zenodo.org/records/23297362): the signal stays below the limit of their search, and some dips fall where the telescope was disturbed.
- TOI-2514.91, [Molina (2026)](https://zenodo.org/records/25058713): their pre-registered sector 109 test gave only a partial result, not a confirmation.
- What I measure for TOI-2514.91: false-positive probability 0.9 percent, nearby false-positive probability 0 percent, on-target probability 0.9999, signal-to-noise 11.4 sigma (`fpp_91.json`). All rules hold, also those for odd and even transits and the strength of the signal.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-2514_TIC-317134140.json](TOI-2514_TIC-317134140.json).
- Public light-curve file list: [TOI-2514_TIC-317134140_light-curve-files.csv](TOI-2514_TIC-317134140_light-curve-files.csv).
- Folded light and transit tables: [TOI-2514.01_transit_folded_light.csv](TOI-2514.01_transit_folded_light.csv) (the numbers of the picture), [TOI-2514.01_folded-light.csv](TOI-2514.01_folded-light.csv), [TOI-2514.01_transits.csv](TOI-2514.01_transits.csv), [TOI-2514.91_transit_folded_light.csv](TOI-2514.91_transit_folded_light.csv) (the numbers of the picture), [TOI-2514.91_folded-light.csv](TOI-2514.91_folded-light.csv), [TOI-2514.91_transits.csv](TOI-2514.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-2514, TIC 317134140, Gaia DR3 and DR4 2970881212822317568, 2MASS J05465263-1701442, WISE J054652.66-170144.5.
- Alternate spellings: TOI2514, TIC-317134140, TIC317134140.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
