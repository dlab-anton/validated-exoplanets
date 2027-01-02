# TIC 231015381: 2 statistically validated planets, .01 (2.5910 days), .91 (16.1023 days)

> Updated on 2026-12-29: corrected who first listed the signal.

> Updated on 2026-12-31: checked candidate listings, known planets and dip descriptions.

> Updated on 2027-01-01: corrected who first listed the signal.

> Updated on 2027-01-02: corrected who first listed the signal.

TIC 231015381, 203 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 231015381.01 | 2.59099 | 2.92 | 2.3 % | 0.98 % | 0.54 % | validated |
| TIC 231015381.91 | 16.10235 | 2.85 | 2.1 % | 0.72 % | 0.37 % | validated |

![Folded light and single transits of TIC 231015381.01, period 2.59099 days](TIC-231015381.01_transit.svg)

![Folded light and single transits of TIC 231015381.91, period 16.10235 days](TIC-231015381.91_transit.svg)

## Who found it

- In the lists I searched, TIC 231015381.01 was first listed by Lafarga and co-authors in Zenodo record 19661443, posted on 2026-04-20. On 2026-08-27, the Exoplanet Follow-up Observing Program (ExoFOP) user lafargamagro, from the same group, listed it again.
- TIC 231015381.91 was not in any public candidate list I searched. Brown in Zenodo record 23297362 (2026) detected the signal. I know of no earlier report of it as a planet candidate.

A search of 40 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO and Gemini did not answer on 2026-12-28. AI readers also checked 5 earlier works for this signal, notably [Lafarga et al. 2026 (zenodo:19661442)](https://zenodo.org/records/19661443), [zenodo:23285521](https://zenodo.org/records/23297362), and found no prior validation.

## Why these pass as planets

- Public TESS light curves show 52 dips of TIC 231015381.01 (2.59099 days) and 6 dips of TIC 231015381.91 (16.10235 days). One dip of TIC 231015381.01, on barycentric Julian day 2460925.91, reads 3,183 ± 494 parts per million where the others give 1,113. Something else may overlap it, or the dip may be missing.
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.54 percent and 0.37 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- For .01: with public TRICERATOPS alone it would not pass (2.3 %); Gaia's limits on unseen companions bring it down.
- For .91: with public TRICERATOPS alone it would not pass (2.1 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- For TIC 231015381.01, [Sharma 2026 (zenodo:25241596)](https://zenodo.org/records/25241596) (2026-12-15) noted: left out of that validation, because the chance rose to 0.0235 without the saturated core of a Euclid image. I measure false-positive probability 0.54 percent with Gaia's limits on companions and no Euclid image (`fpp_01.json`). This answers it.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/4209a4bd0966/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-231015381.json](TIC-231015381.json).
- Public light-curve file list: [TIC-231015381_light-curve-files.csv](TIC-231015381_light-curve-files.csv).
- Folded light and transit tables: [TIC-231015381.01_transit_folded_light.csv](TIC-231015381.01_transit_folded_light.csv) (the numbers of the picture), [TIC-231015381.01_folded-light.csv](TIC-231015381.01_folded-light.csv), [TIC-231015381.01_transits.csv](TIC-231015381.01_transits.csv), [TIC-231015381.91_transit_folded_light.csv](TIC-231015381.91_transit_folded_light.csv) (the numbers of the picture), [TIC-231015381.91_folded-light.csv](TIC-231015381.91_folded-light.csv), [TIC-231015381.91_transits.csv](TIC-231015381.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/4209a4bd0966/src/astronomy/again.py) (`python3 ../../programs/4209a4bd0966/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/4209a4bd0966/src/astronomy/twice.py --odds .` (or [twice](../../programs/4209a4bd0966/tools/twice)).
- Star identifiers: TIC 231015381, Gaia DR3 and DR4 4717913655013884928, 2MASS J01464938-5842174, WISE J014649.48-584217.1, APASS 27162063.
- Alternate spellings: TIC-231015381, TIC231015381.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 6, updated 2027-01-02: corrected who first listed the signal. Earlier versions remain in the repository log.
