# TIC 302905513.01: a statistically validated planet, 2.6 Earth radii, 8.4648 days

> Updated on 2027-01-01: corrected who first listed the signal.

TIC 302905513.01 is a statistically validated planet around TIC 302905513, 99 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 302905513.01 | 8.46481 | 2.63 | 3.6 % | 0.75 % | 0.45 % | validated |

![Folded light and single transits of TIC 302905513.01, period 8.46481 days](TIC-302905513.01_transit.svg)

## Who found it

- In the lists I searched, TIC 302905513.01 was first listed by Lafarga and co-authors in Zenodo record 19661443, posted on 2026-04-20. On 2026-08-27, the Exoplanet Follow-up Observing Program (ExoFOP) user lafargamagro, from the same group, listed it again.

A search of 50 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, ESO, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28. AI readers also checked 4 earlier works for this signal, notably [Lafarga et al. 2026 (zenodo:19661442)](https://zenodo.org/records/19661443), and found no prior validation.

## Why it passes as a planet

- Public TESS light curves show 18 repeating dips of TIC 302905513.01 every 8.46481 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.45 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (3.6 % and 0.28 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- For TIC 302905513.01, [github:eumemic/exoplanets](https://github.com/eumemic/exoplanets/blob/e2eee928fd62/results_public/all_signals_faint_t2.csv.gz#L51424) (2026-11-04) noted: period close to a simple fraction of the star's suspected rotation period, so not vetted. I measure 18 transits, depth 2786 parts per million, signal-to-noise 9.3 sigma, false-positive probability 0.45 percent (`planet_01.json; fpp_01.json; blind_r2_pixels.json`). This answers it.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-302905513.json](TIC-302905513.json).
- Public light-curve file list: [TIC-302905513_light-curve-files.csv](TIC-302905513_light-curve-files.csv).
- Folded light and transit tables: [TIC-302905513.01_transit_folded_light.csv](TIC-302905513.01_transit_folded_light.csv) (the numbers of the picture), [TIC-302905513.01_folded-light.csv](TIC-302905513.01_folded-light.csv), [TIC-302905513.01_transits.csv](TIC-302905513.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 302905513, Gaia DR3 and DR4 885928062402823040, 2MASS J07212165+3021335, WISE J072121.63+302133.7, APASS 49692151.
- Alternate spellings: TIC-302905513, TIC302905513.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
