# TIC 363779498: 2 statistically validated planets, .01 (1.9308 days), .91 (9.2404 days)

> Updated on 2026-12-29: added earlier doubt notes and measurements for TIC 363779498.91.

> Updated on 2026-12-29: corrected who first listed the signal.

> Updated on 2026-12-31: says in the noise rule that the signal came from my own search.

> Updated on 2027-01-01: corrected who first listed the signal.

TIC 363779498, 226 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 363779498.01 | 1.93082 | 2.36 | 4.2 % | 1.54 % | 0.82 % | validated |
| TIC 363779498.91 | 9.24042 | 2.38 | 2 % | 0.71 % | 0.38 % | validated |

![Folded light and single transits of TIC 363779498.01, period 1.93082 days](TIC-363779498.01_transit.svg)

![Folded light and single transits of TIC 363779498.91, period 9.24042 days](TIC-363779498.91_transit.svg)

## Who found it

- In the lists I searched, TIC 363779498.01 was first listed by Lafarga and co-authors in Zenodo record 19661443, posted on 2026-04-20. On 2026-08-27, the Exoplanet Follow-up Observing Program (ExoFOP) user lafargamagro, from the same group, listed it again.
- In the lists I searched, TIC 363779498.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-08.

A search of 44 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO and Gemini did not answer on 2026-12-28. AI readers also checked 5 earlier works for this signal, notably [Lafarga et al. 2026 (zenodo:19661442)](https://zenodo.org/records/19661443), [zenodo:23285521](https://zenodo.org/records/23297362), and found no prior validation.

## Why these pass as planets

- Public TESS light curves show 61 dips of TIC 363779498.01 (1.93082 days) and 12 dips of TIC 363779498.91 (9.24042 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.82 percent and 0.38 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- For .01: with public TRICERATOPS alone it would not pass (4.2 % and 0.47 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- For .91: with public TRICERATOPS alone it would not pass (2 %); Gaia's limits on unseen companions bring it down.
- TIC 363779498.01 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- For TIC 363779498.01, [arXiv:2603.22597](https://zenodo.org/records/19661443) (2026-04-21) noted: a chance of only 0.63 that the dip lies on this star. I measure on-target probability 0.9976, nearby false-positive probability 0 (`planet_01.json; fpp_01.json`). This answers it.
- For TIC 363779498.91, [Agola (2026)](https://github.com/macrogrants/skydex/blob/main/findings/followups/validated-planets-batch-001/all-130-dips-hold-three-planets-need-a-second-look.md) noted: the period could also be 9.24166 or 9.24082 days. With sectors 11, 37, 38, 64, 101 and 102 together, 9.24042 days fits better than 9.24166 days by 73 in chi-square and better than 9.24082 days by 43. This answers it.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-363779498.json](TIC-363779498.json).
- Public light-curve file list: [TIC-363779498_light-curve-files.csv](TIC-363779498_light-curve-files.csv).
- Folded light and transit tables: [TIC-363779498.01_transit_folded_light.csv](TIC-363779498.01_transit_folded_light.csv) (the numbers of the picture), [TIC-363779498.01_folded-light.csv](TIC-363779498.01_folded-light.csv), [TIC-363779498.01_transits.csv](TIC-363779498.01_transits.csv), [TIC-363779498.91_transit_folded_light.csv](TIC-363779498.91_transit_folded_light.csv) (the numbers of the picture), [TIC-363779498.91_folded-light.csv](TIC-363779498.91_folded-light.csv), [TIC-363779498.91_transits.csv](TIC-363779498.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 363779498, Gaia DR3 and DR4 6087119778387800320, 2MASS J13215066-4547199, WISE J132150.68-454719.9, TYC 8248-02108-1.
- Alternate spellings: TIC-363779498, TIC363779498.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 6, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
