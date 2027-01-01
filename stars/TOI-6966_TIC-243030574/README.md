# TOI-6966.01: a statistically validated planet, 2.9 Earth radii, 2.1660 days (TIC 243030574)

> Updated on 2026-12-30: added earlier doubt notes and measurements for TOI-6966.01.

> Updated on 2026-12-31: wrote down that the star is listed in a wide pair.

TOI-6966.01 is a statistically validated planet around TOI-6966 (EPIC 210550063, TIC 243030574), 215 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-6966.01 | 2.16596 | 2.86 | 2.1 % | 1.2 % | 0.81 % | validated |

![Folded light and single transits of TOI-6966.01, period 2.16596 days](TOI-6966.01_transit.svg)

## Who found it

- In the lists I searched, TOI-6966.01 was first listed by Barros et al. 2016.

A search of 49 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28. AI readers also checked 34 earlier works for this signal, notably [github:mobinx/nasa-tabnet-exoplanet](https://github.com/MobinX/nasa-tabnet-exoplanet/blob/a6ceaacfc8457cf102cb5029c53feecfeee439aa/public/model/candidate_predictions_101.json), [github:exocal/exoplanet-candidate-assessment-and-labeling](https://github.com/ExoCAL/Exoplanet-Candidate-Assessment-and-Labeling/blob/013d6de15400414894e0d648d2489019554d6f5c/outputs/K2/dataset_predictions.csv), and found no prior validation.

## Why it passes as a planet

- Public TESS and K2 light curves show 23 repeating dips of TOI-6966.01 every 2.16596 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.81 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- This signal was earlier listed as K2 candidate EPIC 210550063.01 (Barros et al. 2016; Kruse et al. 2019; archive status candidate, not validated).

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.1 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-6966.01, [El-Badry et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021MNRAS.506.2269E): another star 428 arcseconds away moves with this one.
- What I measure for TOI-6966.01: false-positive probability 0.81 percent, nearby false-positive probability 0 percent, on-target probability 0.9974, signal-to-noise 48.7 sigma (`fpp_01.json`). All rules hold, also those for the source of the light.
- For TOI-6966.01, [zenodo:25532748](https://zenodo.org/records/25532749) (2026-12-23) noted: ranked as not a planet by machine learning (planet chance 0.38). I measure false-positive probability 0.81 percent, nearby false-positive probability 0 percent, signal-to-noise 48.7 sigma (`fpp_01.json`). These data cannot settle it.
- For TOI-6966.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io) noted: from the folded light alone, other causes came out above the limit. I measure false-positive probability 0.81 percent and nearby false-positive probability 0 percent, with pixel images and Gaia data added.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-6966_TIC-243030574.json](TOI-6966_TIC-243030574.json).
- Public light-curve file list: [TOI-6966_TIC-243030574_light-curve-files.csv](TOI-6966_TIC-243030574_light-curve-files.csv).
- Folded light and transit tables: [TOI-6966.01_transit_folded_light.csv](TOI-6966.01_transit_folded_light.csv) (the numbers of the picture), [TOI-6966.01_folded-light.csv](TOI-6966.01_folded-light.csv), [TOI-6966.01_transits.csv](TOI-6966.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-6966, EPIC 210550063, TIC 243030574, Gaia DR3 and DR4 45456357610673408, 2MASS J04043165+1613000.
- Alternate spellings: TOI6966, EPIC-210550063, EPIC210550063, TIC-243030574, TIC243030574.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
