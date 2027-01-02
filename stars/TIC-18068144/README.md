# TIC 18068144.01: a statistically validated planet, 2.5 Earth radii, 7.1265 days

> Updated on 2027-01-02: corrected who first listed the signal.

TIC 18068144.01 is a statistically validated planet around TIC 18068144, 157 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 18068144.01 | 7.12647 | 2.45 | 2.4 % | 0.71 % | 0.34 % | validated |

![Folded light and single transits of TIC 18068144.01, period 7.12647 days](TIC-18068144.01_transit.svg)

## Who found it

- In the lists I searched, TIC 18068144.01 was first listed by Lafarga and co-authors in Zenodo record 19661443 on 2026-04-20 (UTC); newly validated here. Also listed by Zenodo record 25132979, 2026-12-13 (UTC). An entry in the Exoplanet Follow-up Observing Program (ExoFOP) with the same number, by user skinner (last changed on 2026-01-26), is another signal on the same star. It is one dip without a period, 2.6 days from the nearest transit of this planet.

A search of 46 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, DataCite, Semantic Scholar, GitHub, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28. AI readers also checked 8 earlier works for this signal, notably [zenodo:18355194](https://zenodo.org/records/18355195), [Lafarga et al. 2026 (zenodo:19661442)](https://zenodo.org/records/19661443), and found no prior validation.

## Why it passes as a planet

- Public TESS light curves show 7 repeating dips of TIC 18068144.01 every 7.12647 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.34 percent. All 22 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.4 %); Gaia's limits on unseen companions bring it down.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/4209a4bd0966/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-18068144.json](TIC-18068144.json).
- Public light-curve file list: [TIC-18068144_light-curve-files.csv](TIC-18068144_light-curve-files.csv).
- Folded light and transit tables: [TIC-18068144.01_transit_folded_light.csv](TIC-18068144.01_transit_folded_light.csv) (the numbers of the picture), [TIC-18068144.01_folded-light.csv](TIC-18068144.01_folded-light.csv), [TIC-18068144.01_transits.csv](TIC-18068144.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/4209a4bd0966/src/astronomy/again.py) (`python3 ../../programs/4209a4bd0966/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/4209a4bd0966/src/astronomy/twice.py --odds .` (or [twice](../../programs/4209a4bd0966/tools/twice)).
- Star identifiers: TIC 18068144, Gaia DR3 and DR4 1532630943247521024, 2MASS J12194781+3924350, WISE J121947.84+392434.7, TYC 3017-01607-1.
- Alternate spellings: TIC-18068144, TIC18068144.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-02: corrected who first listed the signal. Earlier versions remain in the repository log.
