# TIC 298266832.01: a statistically validated planet, 5.4 Earth radii, 7.4588 days

> Updated on 2026-12-31: wrote down that the star is listed in a wide pair.

> Updated on 2027-01-01: corrected who first listed the signal.

TIC 298266832.01 is a statistically validated planet around TIC 298266832, 369 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 298266832.01 | 7.45881 | 5.36 | 2.3 % | 1.1 % | 0.56 % | validated |

![Folded light and single transits of TIC 298266832.01, period 7.45881 days](TIC-298266832.01_transit.svg)

## Who found it

- In the lists I searched, TIC 298266832.01 was first listed by Lafarga and co-authors in Zenodo record 19661443, posted on 2026-04-20. On 2026-08-27, the Exoplanet Follow-up Observing Program (ExoFOP) user lafargamagro, from the same group, listed it again.

A search of 48 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28. AI readers also checked 5 earlier works for this signal, notably [Lafarga et al. 2026 (zenodo:19661442)](https://zenodo.org/records/19661443), and found no prior validation.

## Why it passes as a planet

- Public TESS light curves show 74 repeating dips of TIC 298266832.01 every 7.45881 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.56 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.3 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TIC 298266832.01, [El-Badry et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021MNRAS.506.2269E): another star 32 arcseconds away moves with this one.
- What I measure for TIC 298266832.01: false-positive probability 0.56 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 33.3 sigma (`fpp_01.json`). All rules hold, also those for the source of the light.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-298266832.json](TIC-298266832.json).
- Public light-curve file list: [TIC-298266832_light-curve-files.csv](TIC-298266832_light-curve-files.csv).
- Folded light and transit tables: [TIC-298266832.01_transit_folded_light.csv](TIC-298266832.01_transit_folded_light.csv) (the numbers of the picture), [TIC-298266832.01_folded-light.csv](TIC-298266832.01_folded-light.csv), [TIC-298266832.01_transits.csv](TIC-298266832.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 298266832, Gaia DR3 and DR4 1431173198557190144, 2MASS J16332341+5659490, WISE J163323.39+565949.2, APASS 57385256.
- Alternate spellings: TIC-298266832, TIC298266832.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
