# TIC 321011164.91: a statistically validated planet, 3.7 Earth radii, 22.5784 days

TIC 321011164.91 is a statistically validated planet around TIC 321011164, 244 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 321011164.91 | 22.57841 | 3.67 | 3.6 % | 2 % | 1.3 % | validated |

![Folded light and single transits of TIC 321011164.91, period 22.57841 days](TIC-321011164.91_transit.svg)

## Who found it

- In the lists I searched, TIC 321011164.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-09 (UTC); newly validated here.

A search of 49 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 5 repeating dips of TIC 321011164.91 every 22.57841 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1.3 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (3.6 %); Gaia's limits on unseen companions bring it down.
- TIC 321011164.91 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.
- One external automated catalogue flagged a signal here as doubtful without settling it.

## What others doubted, and what I found

- TIC 321011164.91, [eumemic/exoplanets](<https://github.com/eumemic/exoplanets/blob/e2eee928fd62/candidates/allsky/TIC321011164_P22.578/triceratops_gaia.json>) (3 findings, one shown): mean chance of another cause 0.05187, above my limit of 0.015. ([source](record/finding_sources.json))
- What I measure for TIC 321011164.91: chance of another cause 1.323%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))
- TIC 321011164.91, [eumemic/exoplanets](<https://github.com/eumemic/exoplanets/blob/e2eee928fd62/results_public/products/measurements_allsky.csv>) (2 findings, one shown): chance the dip is on this star 0.62, below my limit of about 0.9933. Shift in the image 3.3 arcseconds. Distance to the nearest possible source 65.65 arcseconds. ([source](record/finding_sources.json))
- What I measure for TIC 321011164.91: shift in the pixel image 3.637 arcseconds. Chance the dip is on this star 1, above the threshold for a clear location (about 0.9933). ([source](record/finding_sources.json))
- TIC 321011164.91, [eumemic/exoplanets](<https://github.com/eumemic/exoplanets/blob/e2eee928fd62/results_public/candidates_allsky.csv>): chance the dip is on this star 0.62, below my limit of about 0.9933. Chance of another cause 0.052, above the stated limit of 0.015. Shift in the image 3.3 arcseconds. Distance to the nearest possible source 65.65 arcseconds. ([source](record/finding_sources.json)) ([definition](record/doubts.json))

TIC 321011164.91 — 8 more findings (1 work) could count against it: the chance of another cause, the place of the dip and neighbouring stars. My own measurements answer each one. 10 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-321011164.json](TIC-321011164.json).
- Public light-curve file list: [TIC-321011164_light-curve-files.csv](TIC-321011164_light-curve-files.csv).
- Folded light and transit tables: [TIC-321011164.91_transit_folded_light.csv](TIC-321011164.91_transit_folded_light.csv) (the numbers of the picture), [TIC-321011164.91_folded-light.csv](TIC-321011164.91_folded-light.csv), [TIC-321011164.91_transits.csv](TIC-321011164.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 321011164, Gaia DR3 and DR4 4948217257489549312, 2MASS J02541141-4118332, WISE J025411.43-411832.9, APASS 19734230.
- Alternate spellings: TIC-321011164, TIC321011164.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
