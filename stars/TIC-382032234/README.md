# TIC 382032234.91: a statistically validated planet, 2.4 Earth radii, 5.4319 days

TIC 382032234.91 is a statistically validated planet around TIC 382032234, 434 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 382032234.91 | 5.43186 | 2.39 | 3.4 % | 1.6 % | 0.9 % | validated |

![Folded light and single transits of TIC 382032234.91, period 5.43186 days](TIC-382032234.91_transit.svg)

## Who found it

- In the lists I searched, TIC 382032234.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-09 (UTC); newly validated here.

A search of 42 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 144 repeating dips of TIC 382032234.91 every 5.43186 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.9 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- Gaia's summary says that the star's velocity varies (the test of Katz et al. 2023). One of its 41 single speeds makes that (106.6 ± 7.4 km/s, 88 km/s from the others); the other 40 agree within their errors (goodness 0.9; a star varies above 4). So I do not take it for a sign of a companion.
- With public TRICERATOPS alone it would not pass (3.4 %); Gaia's limits on unseen companions bring it down.
- TIC 382032234.91 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- TIC 382032234.91, [eumemic/exoplanets](<https://github.com/eumemic/exoplanets/blob/e2eee928fd62/results_public/products/measurements_allsky.csv>) (2 findings, one shown): chance the dip is on this star 0.54, below my limit of about 0.9933. Shift in the image 3 arcseconds. Distance to the nearest possible source 41.67 arcseconds. ([source](record/finding_sources.json))
- What I measure for TIC 382032234.91: chance of another cause 0.904%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. Shift in the pixel image 5.481 arcseconds. Chance the dip is on this star 1, above the threshold for a clear location (about 0.9933). ([source](record/finding_sources.json))

TIC 382032234.91 — 4 more findings (1 work) could count against it: the chance of another cause, the place of the dip and neighbouring stars. My own measurements answer each one. 41 Gaia speeds with a median of 18.19 kilometres per second. The scatter test sets aside 106.6 kilometres per second as probably wrong (87.83 kilometres per second from the rest). No clear swing in step with the dips (fitted swing 2.213 ± 2.041 kilometres per second). 1 more lists it or says less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-382032234.json](TIC-382032234.json).
- Public light-curve file list: [TIC-382032234_light-curve-files.csv](TIC-382032234_light-curve-files.csv).
- Folded light and transit tables: [TIC-382032234.91_transit_folded_light.csv](TIC-382032234.91_transit_folded_light.csv) (the numbers of the picture), [TIC-382032234.91_folded-light.csv](TIC-382032234.91_folded-light.csv), [TIC-382032234.91_transits.csv](TIC-382032234.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 382032234, Gaia DR3 and DR4 4769712674295320320, 2MASS J05160611-5530567, WISE J051606.10-553056.7, APASS 27247075.
- Alternate spellings: TIC-382032234, TIC382032234.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
