# TOI-6851: 2 statistically validated planets, .01 (12.0101 days), .91 (4.7386 days) (TIC 350861689)

> Updated on 2026-12-29: corrected who first listed the signal.

> Updated on 2026-12-30: corrected who first listed the signal.

> Updated on 2026-12-30: added earlier doubt notes and measurements for TOI-6851.01.

> Updated on 2026-12-31: says in the noise rule that the signal came from my own search.

TOI-6851 (TIC 350861689), 137 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-6851.01 | 12.01013 | 2.24 | 2.5 % | 0.69 % | 0.35 % | validated |
| TOI-6851.91 | 4.73858 | 1.42 | 3.6 % | 0.9 % | 0.52 % | validated |

![Folded light and single transits of TOI-6851.01, period 12.01013 days](TOI-6851.01_transit.svg)

![Folded light and single transits of TOI-6851.91, period 4.73858 days](TOI-6851.91_transit.svg)

## Who found it

- In the lists I searched, TOI-6851.01 was first listed by TESS project on 2023-12-12.
- In the lists I searched, TOI-6851.91 was first listed by the Bayesian Exoplanets catalogue on 2026-09-24.

A search of 41 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, ESO and Gemini did not answer on 2026-12-28. AI readers also checked 19 earlier works for this signal, notably [Lafarga et al. 2026 (zenodo:19661442)](https://zenodo.org/records/19661443), [zenodo:19660140](https://zenodo.org/records/19708949), and found no prior validation.

## Why these pass as planets

- Public TESS light curves show 72 dips of TOI-6851.01 (12.01013 days) and 195 dips of TOI-6851.91 (4.73858 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.35 percent and 0.52 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .01: with public TRICERATOPS alone it would not pass (2.5 %); Gaia's limits on unseen companions bring it down.
- For .91: with public TRICERATOPS alone it would not pass (3.6 % and 0.91 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- For TOI-6851.91, [github:eumemic/exoplanets](https://github.com/eumemic/exoplanets/blob/e2eee928fd62/results_public/followup_toi_hosts.csv#L16) (2026-11-04) noted: the dip seems to lie off the star in their pixel test. I measure on-target probability 0.9996, nearby false-positive probability 0 (`planet_91.json; fpp_91.json`). This answers it.
- For TOI-6851.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io) noted: from the folded light alone, other causes came out above the limit. I measure false-positive probability 0.35 percent and nearby false-positive probability 0 percent, with pixel images and Gaia data added.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-6851_TIC-350861689.json](TOI-6851_TIC-350861689.json).
- Public light-curve file list: [TOI-6851_TIC-350861689_light-curve-files.csv](TOI-6851_TIC-350861689_light-curve-files.csv).
- Folded light and transit tables: [TOI-6851.01_transit_folded_light.csv](TOI-6851.01_transit_folded_light.csv) (the numbers of the picture), [TOI-6851.01_folded-light.csv](TOI-6851.01_folded-light.csv), [TOI-6851.01_transits.csv](TOI-6851.01_transits.csv), [TOI-6851.91_transit_folded_light.csv](TOI-6851.91_transit_folded_light.csv) (the numbers of the picture), [TOI-6851.91_folded-light.csv](TOI-6851.91_folded-light.csv), [TOI-6851.91_transits.csv](TOI-6851.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-6851, TIC 350861689, Gaia DR3 and DR4 5495542257326602112, 2MASS J06013528-5828147, WISE J060135.20-582814.6.
- Alternate spellings: TOI6851, TIC-350861689, TIC350861689.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 6, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
