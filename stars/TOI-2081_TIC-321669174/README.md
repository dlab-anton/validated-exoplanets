# TOI-2081.02: a statistically validated planet, 1.3 Earth radii, 5.1097 days (TIC 321669174)

> Updated on 2026-12-30: added earlier doubt notes and measurements for TOI-2081.02.

> Updated on 2026-12-30: added known planets from NASA Exoplanet Archive.

> Updated on 2026-12-31: noted uncounted listed companion from adaptive-optics report.

> Updated on 2026-12-31: named refereed odds from published vetting tables.

> Updated on 2026-12-31: added known planets from NASA Exoplanet Archive.

TOI-2081.02 is a statistically validated planet around TOI-2081 (TIC 321669174), 62 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | With the factor for several planets | Status |
|---|---|---|---|---|---|---|---|
| TOI-2081.02 | 5.10966 | 1.29 | 14 % | 2.6 % | 1.9 % | 0.037 % | validated |

![Folded light and single transits of TOI-2081.02, period 5.10966 days](TOI-2081.02_transit.svg)

## Who found it

- In the lists I searched, TOI-2081.02 was first listed by TESS project on 2023-05-18.

Another planet of this star is already known: TOI-2081 b, 10.51 days (Esparza-Borges et al. 2022).

A search of 45 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar, GitHub, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28. AI readers also checked 29 earlier works for this signal, notably [zenodo:18355194](https://zenodo.org/records/18355195), [zenodo:25446285](https://zenodo.org/records/25446286), and found no prior validation.

## Why it passes as a planet

- Public TESS light curves show 111 repeating dips of TOI-2081.02 every 5.10966 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.037 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Without the other planets around this star, TOI-2081.02 would have a false-positive probability of 1.9 percent and would not pass validation.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- One adaptive-optics report (ShARCS, 28 March 2021) lists a star 7.65 arcsec west, 4.9 mag fainter in Ks, without a stated significance. Gaia Data Release 4 (DR4) and the TESS Input Catalog list no star there, although the catalogue has a fainter one (Ks 15.4) on the other side. I did not count it. If it were real, nearby false-positive probability (NFPP) would be 0.31 and the validation would not hold.

## What others doubted, and what I found

- Valizadegan et al. (2025, TESS sectors 14 to 60) gave TOI-2081.02 an ExoMiner score of 0.386 (below the 0.5 limit). A classifier score is not a false-positive probability. I also use 9 newer TESS sectors (79 to 111 transits, signal-to-noise ratio 8.5 to 11.7), pixel images excluding 16 neighbours, Gaia companion limits, and the multi-planet factor of 54.
- For TOI-2081.02, [ExoMiner++ 2.0](https://zenodo.org/records/18355195) (2026-01-23) noted: a score of 0.317 with sectors 14 to 60; with sectors 14 to 78 it was 0.9635. I measure false-positive probability 0.037 percent, nearby false-positive probability 0 percent, signal-to-noise 11.7 sigma (`planet_02.json; fpp_02.json; bulk.json; blind_apertures_pixels.json`). This answers it.
- For TOI-2081.02, [zenodo:25446285](https://zenodo.org/records/25446286) (2026-12-20) noted: ambiguous score for this star as the source. I measure on-target probability 0.9998, nearby false-positive probability 0 (`planet_02.json`). This answers it.
- For TOI-2081.02, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io) noted: from the folded light alone, other causes came out above the limit. I measure false-positive probability 0.037 percent and nearby false-positive probability 0 percent, with pixel images and Gaia data added.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-2081_TIC-321669174.json](TOI-2081_TIC-321669174.json).
- Public light-curve file list: [TOI-2081_TIC-321669174_light-curve-files.csv](TOI-2081_TIC-321669174_light-curve-files.csv).
- Folded light and transit tables: [TOI-2081.02_transit_folded_light.csv](TOI-2081.02_transit_folded_light.csv) (the numbers of the picture), [TOI-2081.02_folded-light.csv](TOI-2081.02_folded-light.csv), [TOI-2081.02_transits.csv](TOI-2081.02_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-2081, TIC 321669174, Gaia DR3 and DR4 1416730563570869376, 2MASS J17371272+5301326, WISE J173712.60+530132.2.
- Alternate spellings: TOI2081, TIC-321669174, TIC321669174.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 7, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
