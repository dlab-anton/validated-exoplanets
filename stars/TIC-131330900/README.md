# TIC 131330900.01: a statistically validated planet, 4.0 Earth radii, 4.2710 days

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2026-12-31: wrote down that the star is listed in a wide pair.

TIC 131330900.01 is a statistically validated planet around TIC 131330900, 228 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 131330900.01 | 4.27100 | 4.02 | 2.5 % | 0.58 % | 0.25 % | validated |

![Folded light and single transits of TIC 131330900.01, period 4.27100 days](TIC-131330900.01_transit.svg)

## Who found it

- In the lists I searched, TIC 131330900.01 was first listed by Martinho and Valizadegan on 2025-12-10 in Zenodo record 17707413, and again by the Exoplanet Follow-up Observing Program (ExoFOP) user lafargamagro on 2026-08-27.

A search of 47 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO and Gemini did not answer on 2026-12-28. AI readers also checked 4 earlier works for this signal, notably [Lafarga et al. 2026 (zenodo:19661442)](https://zenodo.org/records/19661443), skydex:tic-355579149-transit-candidate, and found no prior validation.

## Why it passes as a planet

- Public TESS light curves show 9 repeating dips of TIC 131330900.01 every 4.27100 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.25 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.5 % and 0.93 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TIC 131330900.01, [El-Badry et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021MNRAS.506.2269E): a second star moves with this one and shares its TESS pixel.
- What I measure for TIC 131330900.01: false-positive probability 0.25 percent, nearby false-positive probability 0 percent, on-target probability 0.9993, signal-to-noise 17.6 sigma (`fpp_01.json`). All rules hold, also those for the source of the light.
- For TIC 131330900.01, [skydex:tic-219329329-transit-candidate](https://github.com/macrogrants/skydex/blob/d02e3552e337/findings/code/tic-219329329-transit-candidate/vetted_s102.csv#L37) (2026-12-23) noted: in sector 102 the dip lay 21.4 arcsec from the star, and a neighbour was closer to it. I measure on-target probability 0.9993, nearby false-positive probability 0 (`planet_01.json; fpp_01.json; blind_r2_pixels.json`). This answers it.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-131330900.json](TIC-131330900.json).
- Public light-curve file list: [TIC-131330900_light-curve-files.csv](TIC-131330900_light-curve-files.csv).
- Folded light and transit tables: [TIC-131330900.01_transit_folded_light.csv](TIC-131330900.01_transit_folded_light.csv) (the numbers of the picture), [TIC-131330900.01_folded-light.csv](TIC-131330900.01_folded-light.csv), [TIC-131330900.01_transits.csv](TIC-131330900.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 131330900, Gaia DR3 6175865794272488192, Gaia DR4 6175865798568168064, 2MASS J13314128-3020225, WISE J133141.28-302022.5.
- Alternate spellings: TIC-131330900, TIC131330900.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
