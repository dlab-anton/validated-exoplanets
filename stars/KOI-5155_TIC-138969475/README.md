# KOI-5155.01: a statistically validated planet, 7.4 Earth radii, 230.1813 days (TIC 138969475)

KOI-5155.01 is a statistically validated planet around KOI-5155 (KIC 5374838, TIC 138969475), 1531 parsecs away, tested with public data from Kepler and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| KOI-5155.01 | 230.18135 | 7.37 | 1.9 % | 1.3 % | 0.44 % | validated |

![Folded light and single transits of KOI-5155.01, period 230.18135 days](KOI-5155.01_transit.svg)

## Who found it

- In the lists I searched, KOI-5155.01 was first listed by Kepler project.

A search of 52 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public Kepler light curves show 3 repeating dips of KOI-5155.01 every 230.18135 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in Kepler light, 2 of 1343 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.44 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (1.9 %); Gaia's limits on unseen companions bring it down.
- One list names a star 1.92 arcsec away, 8.0 mag fainter in F146 ([source](https://github.com/macrogrants/skydex/blob/d02e3552e337/findings/code/roman-wfi-kepler-exoplanet-neighbors/verified_neighbors_final_vetted.csv)). I added it to the odds as a possible source, with full weight.
- One list names a star 2.56 arcsec away, 6.0 mag fainter in F146 ([source](https://github.com/macrogrants/skydex/blob/d02e3552e337/findings/code/roman-wfi-kepler-exoplanet-neighbors/verified_neighbors_final_vetted.csv)). I added it to the odds as a possible source. The measured place of the lost light argues against it (relative weight 0.015).

## What others doubted, and what I found

- KOI-5155.01, [Morton et al. (2016)](https://zenodo.org/records/23751525) ([another record](https://ui.adsabs.harvard.edu/abs/2016ApJ...822...86M)): they give a false-positive probability of 1 percent and keep it a candidate.
- KOI-5155.01, [A calibrated regression on Kepler candidates](https://zenodo.org/records/25624622): their regression gives a low planet score of 0.3049, in its uncertain range.
- KOI-5155.01, [macrogrants/skydex](https://github.com/macrogrants/skydex): newly found neighbour stars raise the radius slightly, from 7.57 to 7.59 Earth radii.
- KOI-5155.01, [Mullally et al. (2015)](https://ui.adsabs.harvard.edu/abs/2015ApJS..217...31M): an early Kepler test gave a high V-shape value of 0.912 but kept the candidate.
- KOI-5155.01, [Virtual Lab: Eksoplanet](https://zenodo.org/records/25200670): their four simple classifiers place it in a grey group.
- What I measure for KOI-5155.01: false-positive probability 0.44 percent, nearby false-positive probability 0 percent, on-target probability 0.9999, signal-to-noise 54.0 sigma (`fpp_01.json`). All rules hold, also those for the source of the light, the odds and the shape of the transit.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [KOI-5155_TIC-138969475.json](KOI-5155_TIC-138969475.json).
- Public light-curve file list: [KOI-5155_TIC-138969475_light-curve-files.csv](KOI-5155_TIC-138969475_light-curve-files.csv).
- Folded light and transit tables: [KOI-5155.01_transit_folded_light.csv](KOI-5155.01_transit_folded_light.csv) (the numbers of the picture), [KOI-5155.01_folded-light.csv](KOI-5155.01_folded-light.csv), [KOI-5155.01_transits.csv](KOI-5155.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: KOI-5155, KIC 5374838, TIC 138969475, Gaia DR3 and DR4 2076599958729221120, 2MASS J19405101+4031008.
- Alternate spellings: KOI5155, KIC-5374838, KIC5374838, TIC-138969475, TIC138969475.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from Kepler and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
