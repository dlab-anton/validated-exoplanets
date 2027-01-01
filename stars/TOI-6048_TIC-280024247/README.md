# TOI-6048.01: a statistically validated planet, 5.7 Earth radii, 5.4948 days (TIC 280024247)

> Updated on 2026-12-31: corrected what other works say about the signal.

TOI-6048.01 is a statistically validated planet around TOI-6048 (TIC 280024247), 276 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-6048.01 | 5.49477 | 5.68 | 4.3 % | 1.7 % | 0.79 % | validated |

![Folded light and single transits of TOI-6048.01, period 5.49477 days](TOI-6048.01_transit.svg)

## Who found it

- In the lists I searched, TOI-6048.01 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user wzhou on 2023-02-07.

A search of 49 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 12 repeating dips of TOI-6048.01 every 5.49477 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images rule out 45 of 46 nearby stars as the source of the dip. The false-positive probability counts the other one.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.79 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (4.3 %); Gaia's limits on unseen companions bring it down.
- TOI-6048.01 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- TOI-6048.01, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/): the field is crowded, and odd and even transits may differ in depth.
- TOI-6048.01, [Machine-learned rankings of open TESS candidates](https://zenodo.org/records/25532749): the score for a planet is low or unsure.
- TOI-6048.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): a neighbouring star is close enough to be the source of the dip.
- TOI-6048.01, [TESS candidates and Gaia's eclipsing pairs](https://zenodo.org/records/24857121): a word in the note on ExoFOP hints at two stars.
- TOI-6048.01, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/): the field is crowded, and odd and even transits seemed unequally deep.
- TOI-6048.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- TOI-6048.01, [Lafarga et al. (2026)](https://zenodo.org/records/19661443): they leave a chance of 20 per cent that the light is lost on a nearby star.
- What I measure for TOI-6048.01: false-positive probability 0.79 percent, nearby false-positive probability 0 percent, on-target probability 0.3548, signal-to-noise 20.3 sigma (`fpp_01.json`). All rules hold, also those for odd and even transits, the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-6048_TIC-280024247.json](TOI-6048_TIC-280024247.json).
- Public light-curve file list: [TOI-6048_TIC-280024247_light-curve-files.csv](TOI-6048_TIC-280024247_light-curve-files.csv).
- Folded light and transit tables: [TOI-6048.01_transit_folded_light.csv](TOI-6048.01_transit_folded_light.csv) (the numbers of the picture), [TOI-6048.01_folded-light.csv](TOI-6048.01_folded-light.csv), [TOI-6048.01_transits.csv](TOI-6048.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-6048, TIC 280024247, Gaia DR3 and DR4 450323614434887936, Gaia DR3 450323614436230656, 2MASS J03332575+5959198.
- Alternate spellings: TOI6048, TIC-280024247, TIC280024247.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
