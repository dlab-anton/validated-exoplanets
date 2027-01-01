# TIC 136971390.01: a statistically validated planet, 1.8 Earth radii, 2.1585 days

> Updated on 2026-12-31: wrote down that the star is listed in a wide pair.

> Updated on 2027-01-01: corrected who first listed the signal.

TIC 136971390.01 is a statistically validated planet around TIC 136971390, 84 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 136971390.01 | 2.15855 | 1.78 | 7.2 % | 1.7 % | 1.1 % | validated |

![Folded light and single transits of TIC 136971390.01, period 2.15855 days](TIC-136971390.01_transit.svg)

## Who found it

- In the lists I searched, TIC 136971390.01 was first listed by Lafarga and co-authors in Zenodo record 19661443, posted on 2026-04-20. On 2026-08-27, the Exoplanet Follow-up Observing Program (ExoFOP) user lafargamagro, from the same group, listed it again.

A search of 48 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, ESO, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28. AI readers also checked 5 earlier works for this signal, notably [Lafarga et al. 2026 (zenodo:19661442)](https://zenodo.org/records/19661443), [github:derek/transit-trials](https://github.com/derek/transit-trials/tree/82065dddd2d5), and found no prior validation.

## Why it passes as a planet

- Public TESS light curves show 45 repeating dips of TIC 136971390.01 every 2.15855 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1.1 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (7.2 %); Gaia's limits on unseen companions bring it down.
- TIC 136971390.01 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- TIC 136971390.01, [El-Badry et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021MNRAS.506.2269E): a second star moves with this one and shares its TESS pixel.
- What I measure for TIC 136971390.01: false-positive probability 1.1 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 9.7 sigma (`fpp_01.json`). All rules hold, also those for the source of the light.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-136971390.json](TIC-136971390.json).
- Public light-curve file list: [TIC-136971390_light-curve-files.csv](TIC-136971390_light-curve-files.csv).
- Folded light and transit tables: [TIC-136971390.01_transit_folded_light.csv](TIC-136971390.01_transit_folded_light.csv) (the numbers of the picture), [TIC-136971390.01_folded-light.csv](TIC-136971390.01_folded-light.csv), [TIC-136971390.01_transits.csv](TIC-136971390.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 136971390, Gaia DR3 and DR4 1531069980336199424, 2MASS J12504190+4653421, WISE J125041.86+465342.7, APASS 55052501.
- Alternate spellings: TIC-136971390, TIC136971390.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
