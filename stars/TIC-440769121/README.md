# TIC 440769121: 2 statistically validated planets, .91 (6.7827 days), .92 (10.1766 days)

> Updated on 2026-12-29: corrected who first listed the signal.

> Updated on 2026-12-31: says in the noise rule that the signal came from my own search.

> Updated on 2027-01-02: corrected who first listed the signal.

TIC 440769121, 154 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 440769121.91 | 6.78273 | 2.22 | 8.2 % | 1.7 % | 1.1 % | validated |
| TIC 440769121.92 | 10.17659 | 2.28 | 5.4 % | 1.3 % | 0.79 % | validated |

![Folded light and single transits of TIC 440769121.91, period 6.78273 days](TIC-440769121.91_transit.svg)

![Folded light and single transits of TIC 440769121.92, period 10.17659 days](TIC-440769121.92_transit.svg)

## Who found it

- In the lists I searched, TIC 440769121.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-09, and as a planet candidate by Edwards on 2026-11-14 in Zenodo record 24236098.
- In the lists I searched, TIC 440769121.92 was first listed by Zenodo record 24236098 on 2026-11-15 (UTC); newly validated here. Brown in Zenodo record 23297362 (2026) detected the signal too.

A search of 49 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28. AI readers also checked 7 earlier works for this signal, notably [github:eumemic/exoplanets](https://github.com/eumemic/exoplanets/tree/e2eee928fd62), [zenodo:24680207](https://zenodo.org/records/25560509;zenodo:25648885), and found no prior validation.

## Why these pass as planets

- Public TESS light curves show 16 dips of TIC 440769121.91 (6.78273 days) and 9 dips of TIC 440769121.92 (10.17659 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1.1 percent and 0.79 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .91: with public TRICERATOPS alone it would not pass (8.2 % and 4 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- For .92: with public TRICERATOPS alone it would not pass (5.4 % and 1.8 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- TIC 440769121.91 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- For TIC 440769121.91, [Planet Candidates from Combined TESS, Gaia, SPHEREx and Roman Data](https://zenodo.org/records/25648885) (2026-12-26) noted: possibly a binary star; pixel test unclear. I measure on-target probability 0.9999, nearby false-positive probability 0 (`catalogues.json; star.json; planet_91.json; fpp_91.json`). This answers it.
- For TIC 440769121.91, [zenodo:24236098](https://zenodo.org/records/24236098) (2026-11-14) noted: 2 of 16 dips fall together with momentum dumps of the spacecraft. I measure on-target probability 0.9999, offset 3.49 arcsec (0.42 sigma), false-positive probability 1.1 percent (`planet_91.json`). This answers it.
- For TIC 440769121.91, [github:eumemic/exoplanets](https://github.com/eumemic/exoplanets) (2026-11-04) noted: the dip seems to lie off the star in their pixel test. I measure 5-sector on-target probability 0.9999, offset 3.49 arcsec (0.42 sigma), false-positive probability 1.1 percent (`planet_91.json`). This answers it.
- For TIC 440769121.92, [Planet Candidates from Combined TESS, Gaia, SPHEREx and Roman Data](https://zenodo.org/records/25648885) (2026-12-26) noted: possibly a binary star; pixel test unclear. I measure on-target probability 1.0000, nearby false-positive probability 0 (`catalogues.json; star.json; planet_92.json; fpp_92.json`). This answers it.
- For TIC 440769121.92, [zenodo:24236098](https://zenodo.org/records/24236098) (2026-11-14) noted: the dip seems to lie 8.8 arcsec from the star when sector 46 is left out. I measure 5-sector on-target probability 1.0000, offset 0.68 arcsec (0.01 sigma), false-positive probability 0.79 percent (`planet_92.json`). This answers it.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/4209a4bd0966/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-440769121.json](TIC-440769121.json).
- Public light-curve file list: [TIC-440769121_light-curve-files.csv](TIC-440769121_light-curve-files.csv).
- Folded light and transit tables: [TIC-440769121.91_transit_folded_light.csv](TIC-440769121.91_transit_folded_light.csv) (the numbers of the picture), [TIC-440769121.91_folded-light.csv](TIC-440769121.91_folded-light.csv), [TIC-440769121.91_transits.csv](TIC-440769121.91_transits.csv), [TIC-440769121.92_transit_folded_light.csv](TIC-440769121.92_transit_folded_light.csv) (the numbers of the picture), [TIC-440769121.92_folded-light.csv](TIC-440769121.92_folded-light.csv), [TIC-440769121.92_transits.csv](TIC-440769121.92_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/4209a4bd0966/src/astronomy/again.py) (`python3 ../../programs/4209a4bd0966/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/4209a4bd0966/src/astronomy/twice.py --odds .` (or [twice](../../programs/4209a4bd0966/tools/twice)).
- Star identifiers: TIC 440769121, Gaia DR3 and DR4 3360738143057283712, 2MASS J07141392+1745337, WISE J071413.94+174533.6, TYC 1350-00918-1.
- Alternate spellings: TIC-440769121, TIC440769121.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-02: corrected who first listed the signal. Earlier versions remain in the repository log.
