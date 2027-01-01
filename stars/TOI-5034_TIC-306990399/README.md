# TOI-5034: 2 statistically validated planets, .01 (8.7040 days), .91 (13.3753 days) (TIC 306990399)

> Updated on 2026-12-30: added earlier doubt notes and measurements for TOI-5034.01.

> Updated on 2026-12-30: added signal 91.

> Updated on 2026-12-31: says in the noise rule that the signal came from my own search.

> Updated on 2026-12-31: corrected who listed the signal first.

TOI-5034 (TIC 306990399), 216 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia. I first published TOI-5034.91 in December 2026 (DOI below) and measure it again here with one program; nothing here is a new discovery.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-5034.01 | 8.70396 | 3.59 | 2.1 % | 0.66 % | 0.43 % | validated |
| TOI-5034.91 | 13.37530 | 3.36 | 0.91 % | 0.31 % | 0.18 % | validated |

- TOI-5034.91: first published on 2026-12-06, [10.5281/zenodo.24891547](https://doi.org/10.5281/zenodo.24891547); measured again with the current program. Period 13.37544 days then, 13.37530 days now; radius 3.34 Earth radii then, 3.36 Earth radii now.

![Folded light and single transits of TOI-5034.01, period 8.70396 days](TOI-5034.01_transit.svg)

![Folded light and single transits of TOI-5034.91, period 13.37530 days](TOI-5034.91_transit.svg)

## Who found it

- In the lists I searched, TOI-5034.01 was first listed by TESS project on 2022-01-06.
- In the lists I searched, TOI-5034.91 was first listed by the TESS mission's own signal search, Planet Hunters TESS, the Bayesian Exoplanets catalogue on 2026-05-20, and eumemic/exoplanets on GitHub on 2026-10-08.

A search of 42 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, DataCite, Semantic Scholar and Gemini did not answer on 2026-12-29. Earlier work was searched on 2026-12-06, before the first publication on 2026-12-06 ([10.5281/zenodo.24891547](https://doi.org/10.5281/zenodo.24891547)).

## Why these pass as planets

- Public TESS light curves show 19 dips of TOI-5034.01 (8.70396 days) and 17 dips of TOI-5034.91 (13.37530 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.43 percent and 0.18 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .01: with public TRICERATOPS alone it would not pass (2.1 % and 0.47 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-5034.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): a neighbouring star is close enough to be the source of the dip.
- TOI-5034.01, [Hunt v2](https://zenodo.org/records/24571362): six neighbours are bright enough to make the dip.
- What I measure for TOI-5034.01: false-positive probability 0.43 percent, nearby false-positive probability 0 percent, on-target probability 0.9981, signal-to-noise 18.4 sigma (`fpp_01.json`). All rules hold, also those for the source of the light.
- For TOI-5034.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io) noted: from the folded light alone, two stars that eclipse each other came out more likely than a planet. I measure false-positive probability 0.43 percent and nearby false-positive probability 0 percent, with pixel images and Gaia data added.
- For TOI-5034.91, [Zenodo 24891547 and Zenodo 23297362](https://doi.org/10.5281/zenodo.24891547) (2026-12-06) noted: its December period differs by 2.7 sigma (12.3 seconds) and an early half-search did not recover it. This 9-sector fit uses 17 transits across all 8 parts with odd-even 0.1 sigma and a false-positive probability of 0.18 percent.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-5034_TIC-306990399.json](TOI-5034_TIC-306990399.json).
- Public light-curve file list: [TOI-5034_TIC-306990399_light-curve-files.csv](TOI-5034_TIC-306990399_light-curve-files.csv).
- Folded light and transit tables: [TOI-5034.01_transit_folded_light.csv](TOI-5034.01_transit_folded_light.csv) (the numbers of the picture), [TOI-5034.01_folded-light.csv](TOI-5034.01_folded-light.csv), [TOI-5034.01_transits.csv](TOI-5034.01_transits.csv), [TOI-5034.91_transit_folded_light.csv](TOI-5034.91_transit_folded_light.csv) (the numbers of the picture), [TOI-5034.91_folded-light.csv](TOI-5034.91_folded-light.csv), [TOI-5034.91_transits.csv](TOI-5034.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-5034, TIC 306990399, Gaia DR3 and DR4 5909772233623309568, 2MASS J17474790-6231387, WISE J174747.91-623138.8.
- Alternate spellings: TOI5034, TIC-306990399, TIC306990399.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 6, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
