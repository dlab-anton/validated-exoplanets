# TOI-7698: 3 statistically validated planets, .01 (4.5701 days), .02 (14.7158 days), .03 (1.2377 days) (TIC 241577487)

> Updated on 2026-12-30: added earlier doubt notes and measurements for TOI-7698.01, TOI-7698.02, TOI-7698.03.

TOI-7698 (TIC 241577487), 108 parsecs away, has 3 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-7698.01 | 4.57013 | 1.74 | 6.5 % | 1.6 % | 0.78 % | validated |
| TOI-7698.02 | 14.71578 | 2.12 | 3.9 % | 0.91 % | 0.47 % | validated |
| TOI-7698.03 | 1.23772 | 1.29 | 6.7 % | 1.8 % | 0.93 % | validated |

![Folded light and single transits of TOI-7698.01, period 4.57013 days](TOI-7698.01_transit.svg)

![Folded light and single transits of TOI-7698.02, period 14.71578 days](TOI-7698.02_transit.svg)

![Folded light and single transits of TOI-7698.03, period 1.23772 days](TOI-7698.03_transit.svg)

## Who found it

- In the lists I searched, TOI-7698.01 was first listed by TESS project on 2026-03-05.
- In the lists I searched, TOI-7698.02 was first listed by TESS project on 2026-03-05.
- In the lists I searched, TOI-7698.03 was first listed by TESS project on 2026-03-05.

A search of 49 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28. AI readers also checked 14 earlier works for this signal, notably [zenodo:19660140](https://zenodo.org/records/19708949), [zenodo:25430915](https://zenodo.org/records/25430916), and found no prior validation.

## Why these pass as planets

- Public TESS light curves show 100 repeating dips across 3 signals, with periods from 1.23772 to 14.71578 days.
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.47 percent to 0.93 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .01: with public TRICERATOPS alone it would not pass (6.5 %); Gaia's limits on unseen companions bring it down.
- For .02: with public TRICERATOPS alone it would not pass (3.9 %); Gaia's limits on unseen companions bring it down.
- For .03: with public TRICERATOPS alone it would not pass (6.7 %); Gaia's limits on unseen companions bring it down.
- TOI-7698.01 and TOI-7698.03 pass below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- For TOI-7698.01, [zenodo:25532748](https://zenodo.org/records/25532749) (2026-12-23) noted: ranked as not a planet by machine learning (planet chance 0.38). I measure false-positive probability 0.78 percent, nearby false-positive probability 0 percent, signal-to-noise 11.6 sigma (`fpp_01.json`). These data cannot settle it.
- For TOI-7698.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io) noted: from the folded light alone, other causes came out above the limit. I measure false-positive probability 0.78 percent and nearby false-positive probability 0 percent, with pixel images and Gaia data added.
- For TOI-7698.02, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io) noted: from the folded light alone, other causes came out above the limit. I measure false-positive probability 0.47 percent and nearby false-positive probability 0 percent, with pixel images and Gaia data added.
- For TOI-7698.03, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io) noted: from the folded light alone, other causes came out above the limit. I measure false-positive probability 0.93 percent and nearby false-positive probability 7.7e-06 percent, with pixel images and Gaia data added.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-7698_TIC-241577487.json](TOI-7698_TIC-241577487.json).
- Public light-curve file list: [TOI-7698_TIC-241577487_light-curve-files.csv](TOI-7698_TIC-241577487_light-curve-files.csv).
- Folded light and transit tables: [TOI-7698.01_transit_folded_light.csv](TOI-7698.01_transit_folded_light.csv) (the numbers of the picture), [TOI-7698.01_folded-light.csv](TOI-7698.01_folded-light.csv), [TOI-7698.01_transits.csv](TOI-7698.01_transits.csv), [TOI-7698.02_transit_folded_light.csv](TOI-7698.02_transit_folded_light.csv) (the numbers of the picture), [TOI-7698.02_folded-light.csv](TOI-7698.02_folded-light.csv), [TOI-7698.02_transits.csv](TOI-7698.02_transits.csv), [TOI-7698.03_transit_folded_light.csv](TOI-7698.03_transit_folded_light.csv) (the numbers of the picture), [TOI-7698.03_folded-light.csv](TOI-7698.03_folded-light.csv), [TOI-7698.03_transits.csv](TOI-7698.03_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-7698, TIC 241577487, Gaia DR3 and DR4 2505430727869990528, 2MASS J01434275-0237410, WISE J014342.76-023741.4.
- Alternate spellings: TOI7698, TIC-241577487, TIC241577487.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
