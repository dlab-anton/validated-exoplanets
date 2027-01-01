# TIC 313303774: 3 statistically validated planets, .01 (10.6879 days), .91 (4.5361 days), .92 (37.5004 days)

> Updated on 2026-12-29: corrected who first listed the signal.

> Updated on 2026-12-31: checked candidate listings, known planets and dip descriptions.

> Updated on 2027-01-01: corrected who first listed the signal.

TIC 313303774, 239 parsecs away, has 3 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 313303774.01 | 10.68794 | 2.84 | 2.3 % | 0.59 % | 0.31 % | validated |
| TIC 313303774.91 | 4.53606 | 2.36 | 3.6 % | 1.1 % | 0.56 % | validated |
| TIC 313303774.92 | 37.50043 | 3.00 | 1.9 % | 0.54 % | 0.28 % | validated |

![Folded light and single transits of TIC 313303774.01, period 10.68794 days](TIC-313303774.01_transit.svg)

![Folded light and single transits of TIC 313303774.91, period 4.53606 days](TIC-313303774.91_transit.svg)

![Folded light and single transits of TIC 313303774.92, period 37.50043 days](TIC-313303774.92_transit.svg)

## Who found it

- In the lists I searched, TIC 313303774.01 was first listed by Lafarga and co-authors in Zenodo record 19661443, posted on 2026-04-20. On 2026-08-27, the Exoplanet Follow-up Observing Program (ExoFOP) user lafargamagro, from the same group, listed it again.
- In the lists I searched, TIC 313303774.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-08.
- TIC 313303774.92 was not in any public candidate list I searched.

A search of 48 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28. AI readers also checked 10 earlier works for this signal, notably [Lafarga et al. 2026 (zenodo:19661442)](https://zenodo.org/records/19661443), [github:eumemic/exoplanets](https://github.com/eumemic/exoplanets/tree/e2eee928fd62), and found no prior validation.

## Why these pass as planets

- Public TESS light curves show 51 repeating dips across 3 signals, with periods from 4.53606 to 37.50043 days.
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.28 percent to 0.56 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- For .01: with public TRICERATOPS alone it would not pass (2.3 % and 0.73 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- For .91: with public TRICERATOPS alone it would not pass (3.6 % and 0.6 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- For .92: with public TRICERATOPS alone it would not pass (1.9 % and 0.46 % for a neighbouring star); pixel images that exclude neighbouring stars bring it down.

## What others doubted, and what I found

- For TIC 313303774.91, [github:eumemic/exoplanets](https://github.com/eumemic/exoplanets/blob/e2eee928fd62/validation/centroid_sectors.csv#L98) (2026-11-04) noted: their pixel test preferred a neighbour 17.15 arcsec away. I measure on-target probability 0.9998, nearby false-positive probability 0 (`planet_91.json; fpp_91.json; blind_diff_minus_oot.json; blind_apertures_pixels.json`). This answers it.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-313303774.json](TIC-313303774.json).
- Public light-curve file list: [TIC-313303774_light-curve-files.csv](TIC-313303774_light-curve-files.csv).
- Folded light and transit tables: [TIC-313303774.01_transit_folded_light.csv](TIC-313303774.01_transit_folded_light.csv) (the numbers of the picture), [TIC-313303774.01_folded-light.csv](TIC-313303774.01_folded-light.csv), [TIC-313303774.01_transits.csv](TIC-313303774.01_transits.csv), [TIC-313303774.91_transit_folded_light.csv](TIC-313303774.91_transit_folded_light.csv) (the numbers of the picture), [TIC-313303774.91_folded-light.csv](TIC-313303774.91_folded-light.csv), [TIC-313303774.91_transits.csv](TIC-313303774.91_transits.csv), [TIC-313303774.92_transit_folded_light.csv](TIC-313303774.92_transit_folded_light.csv) (the numbers of the picture), [TIC-313303774.92_folded-light.csv](TIC-313303774.92_folded-light.csv), [TIC-313303774.92_transits.csv](TIC-313303774.92_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 313303774, Gaia DR3 and DR4 1125457392068986624, 2MASS J09012716+7627566, WISE J090127.15+762756.3, APASS 60877592.
- Alternate spellings: TIC-313303774, TIC313303774.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
