# TIC 457135306.01: a statistically validated planet, 2.1 Earth radii, 9.3265 days

> Updated on 2027-01-01: corrected who first listed the signal.

TIC 457135306.01 is a statistically validated planet around TIC 457135306, 75 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 457135306.01 | 9.32651 | 2.08 | 4.2 % | 0.54 % | 0.34 % | validated |

![Folded light and single transits of TIC 457135306.01, period 9.32651 days](TIC-457135306.01_transit.svg)

## Who found it

- In the lists I searched, TIC 457135306.01 was first listed by Lafarga and co-authors in Zenodo record 19661443, posted on 2026-04-20. On 2026-08-27, the Exoplanet Follow-up Observing Program (ExoFOP) user lafargamagro, from the same group, listed it again.

A search of 45 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar, GitHub, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28. AI readers also checked 3 earlier works for this signal, notably [Lafarga et al. 2026 (zenodo:19661442)](https://zenodo.org/records/19661443), and found no prior validation.

## Why it passes as a planet

- Public TESS light curves show 8 repeating dips of TIC 457135306.01 every 9.32651 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.34 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (4.2 % and 1.3 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- For TIC 457135306.01, [arXiv:2603.22597](https://zenodo.org/records/19661443) (2026-04-21) noted: a weak transit and correlated noise, seen by eye. I measure 8 transits, depth 1169 parts per million, signal-to-noise 9.0 sigma, false-positive probability 0.34 percent (`planet_01.json; fpp_01.json; blind_r2_rot_rednoise.json`). This answers it.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-457135306.json](TIC-457135306.json).
- Public light-curve file list: [TIC-457135306_light-curve-files.csv](TIC-457135306_light-curve-files.csv).
- Folded light and transit tables: [TIC-457135306.01_transit_folded_light.csv](TIC-457135306.01_transit_folded_light.csv) (the numbers of the picture), [TIC-457135306.01_folded-light.csv](TIC-457135306.01_folded-light.csv), [TIC-457135306.01_transits.csv](TIC-457135306.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 457135306, Gaia DR3 and DR4 1019867678384726528, 2MASS J09234212+5244395, WISE J092342.08+524439.2, APASS 55583144.
- Alternate spellings: TIC-457135306, TIC457135306.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
