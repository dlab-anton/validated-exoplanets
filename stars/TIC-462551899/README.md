# TIC 462551899: 2 statistically validated planets, .01 (9.0204 days), .91 (4.3530 days)

> Updated on 2026-12-29: corrected who first listed the signal.

> Updated on 2026-12-31: says in the noise rule that the signal came from my own search.

> Updated on 2027-01-01: corrected who first listed the signal.

TIC 462551899, 536 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 462551899.01 | 9.02037 | 4.37 | 3.5 % | 0.77 % | 0.47 % | validated |
| TIC 462551899.91 | 4.35297 | 3.02 | 2.7 % | 0.68 % | 0.43 % | validated |

![Folded light and single transits of TIC 462551899.01, period 9.02037 days](TIC-462551899.01_transit.svg)

![Folded light and single transits of TIC 462551899.91, period 4.35297 days](TIC-462551899.91_transit.svg)

## Who found it

- In the lists I searched, TIC 462551899.01 was first listed by Lafarga and co-authors in Zenodo record 19661443, posted on 2026-04-20. On 2026-08-27, the Exoplanet Follow-up Observing Program (ExoFOP) user lafargamagro, from the same group, listed it again.
- In the lists I searched, TIC 462551899.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.

A search of 47 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28. AI readers also checked 5 earlier works for this signal, notably [Lafarga et al. 2026 (zenodo:19661442)](https://zenodo.org/records/19661443), [github:eumemic/exoplanets](https://github.com/eumemic/exoplanets/tree/e2eee928fd62), and found no prior validation.

## Why these pass as planets

- Public TESS light curves show 39 dips of TIC 462551899.01 (9.02037 days) and 80 dips of TIC 462551899.91 (4.35297 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.47 percent and 0.43 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- For .01: with public TRICERATOPS alone it would not pass (3.5 % and 2 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- For .91: with public TRICERATOPS alone it would not pass (2.7 % and 1.4 % for a neighbouring star); pixel images that exclude neighbouring stars bring it down.

## What others doubted, and what I found

- For TIC 462551899.91, [github:eumemic/exoplanets](https://github.com/eumemic/exoplanets/blob/e2eee928fd62/results_public/candidates_allsky.csv#L1644) (2026-11-04) noted: likely a false alarm, by the strength of the signal and a classifier. I measure on-target probability 0.9995, nearby false-positive probability 0 (`planet_91.json; fpp_91.json; blind_diff_minus_oot.json`). This answers it.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-462551899.json](TIC-462551899.json).
- Public light-curve file list: [TIC-462551899_light-curve-files.csv](TIC-462551899_light-curve-files.csv).
- Folded light and transit tables: [TIC-462551899.01_transit_folded_light.csv](TIC-462551899.01_transit_folded_light.csv) (the numbers of the picture), [TIC-462551899.01_folded-light.csv](TIC-462551899.01_folded-light.csv), [TIC-462551899.01_transits.csv](TIC-462551899.01_transits.csv), [TIC-462551899.91_transit_folded_light.csv](TIC-462551899.91_transit_folded_light.csv) (the numbers of the picture), [TIC-462551899.91_folded-light.csv](TIC-462551899.91_folded-light.csv), [TIC-462551899.91_transits.csv](TIC-462551899.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 462551899, Gaia DR3 and DR4 1698609816963017472, 2MASS J14575280+7222455, WISE J145752.83+722245.4, APASS 60272627.
- Alternate spellings: TIC-462551899, TIC462551899.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
