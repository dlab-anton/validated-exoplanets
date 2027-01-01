# TOI-2297.01: a statistically validated planet, 1.8 Earth radii, 22.0484 days (TIC 233500935)

> Updated on 2026-12-30: added earlier doubt notes and measurements for TOI-2297.01.

TOI-2297.01 is a statistically validated planet around TOI-2297 (TIC 233500935), 167 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-2297.01 | 22.04838 | 1.80 | 6.2 % | 2 % | 0.96 % | validated |

![Folded light and single transits of TOI-2297.01, period 22.04838 days](TOI-2297.01_transit.svg)

## Who found it

- In the lists I searched, TOI-2297.01 was first listed by TESS project on 2020-09-30.

A search of 49 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 37 repeating dips of TOI-2297.01 every 22.04838 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.96 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (6.2 % and 0.32 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- TOI-2297.01 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- TOI-2297.01, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/): the signal is weak.
- TOI-2297.01, [Guerrero et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021ApJS..254...39G): the dip is pointed, as a grazing pair of stars would make it.
- TOI-2297.01, [Hotnisky et al. (2026)](https://arxiv.org/abs/2606.13789): the signal stays below the limit of their search.
- What I measure for TOI-2297.01: false-positive probability 0.96 percent, nearby false-positive probability 0 percent, on-target probability 0.9999, signal-to-noise 10.8 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the strength of the signal.
- For TOI-2297.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io) noted: from the folded light alone, other causes came out above the limit. I measure false-positive probability 0.96 percent and nearby false-positive probability 0 percent, with pixel images and Gaia data added.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-2297_TIC-233500935.json](TOI-2297_TIC-233500935.json).
- Public light-curve file list: [TOI-2297_TIC-233500935_light-curve-files.csv](TOI-2297_TIC-233500935_light-curve-files.csv).
- Folded light and transit tables: [TOI-2297.01_transit_folded_light.csv](TOI-2297.01_transit_folded_light.csv) (the numbers of the picture), [TOI-2297.01_folded-light.csv](TOI-2297.01_folded-light.csv), [TOI-2297.01_transits.csv](TOI-2297.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-2297, TIC 233500935, Gaia DR3 and DR4 1704917234135541760, 2MASS J16425760+7626570, WISE J164257.58+762658.1.
- Alternate spellings: TOI2297, TIC-233500935, TIC233500935.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
