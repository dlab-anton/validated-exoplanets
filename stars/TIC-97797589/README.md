# TIC 97797589.91: a statistically validated planet, 2.8 Earth radii, 14.8413 days

TIC 97797589.91 is a statistically validated planet around TIC 97797589, 168 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 97797589.91 | 14.84129 | 2.77 | 2 % | 0.45 % | 0.25 % | validated |

![Folded light and single transits of TIC 97797589.91, period 14.84129 days](TIC-97797589.91_transit.svg)

## Who found it

- In the lists I searched, TIC 97797589.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-09 (UTC); newly validated here. Also listed by AClaybrook/tess-planet-candidates on GitHub, 2026-12-13 (UTC); Claybrook in Zenodo record 25143369, 2026-12-13 (UTC).

A search of 50 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 9 repeating dips of TIC 97797589.91 every 14.84129 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.25 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2 % and 0.6 % for a neighbouring star); pixel images that exclude neighbouring stars bring it down.
- One external automated catalogue flagged a signal here as doubtful without settling it.
- A second star moves with this one, 174.3 arcsec away and 0.8 mag fainter (El-Badry et al. 2021).

## What others doubted, and what I found

- TIC 97797589.91, [Patil (2026)](<https://zenodo.org/records/24182150>) (5 findings, one shown): “their conditional TRICERATOPS false-positive probabilities are 0.016 to 0.11.” (24182150/record.md@1196). ([source](record/finding_sources.json))
- TIC 97797589.91, [eumemic/exoplanets](<https://github.com/eumemic/exoplanets/blob/e2eee928fd62/results_public/products/triceratops.csv>) (4 findings, one shown): mean chance of another cause 0.01685, above my limit of 0.015. ([source](record/finding_sources.json))
- TIC 97797589.91, [Predicted transit times for five TESS planet candidates, 2026 November to 2028 December](<https://doi.org/10.5281/zenodo.24182149>): “their conditional TRICERATOPS false-positive probabilities are 0.016 to 0.11.” (10.5281/zenodo.24182149). ([source](record/finding_sources.json))
- What I measure for TIC 97797589.91: chance of another cause 0.2532%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))
- TIC 97797589.91, [eumemic/exoplanets](<https://github.com/eumemic/exoplanets/blob/e2eee928fd62/results_public/candidates_allsky.csv>) (2 findings, one shown): chance the dip is on this star 0.48, below my limit of about 0.9933. Chance of another cause 0.017, above the stated limit of 0.015. Shift in the image 2.3 arcseconds. Distance to the nearest possible source 20.14 arcseconds. ([source](record/finding_sources.json)) ([definition](record/doubts.json))
- What I measure for TIC 97797589.91: shift in the pixel image 3.173 arcseconds. Chance the dip is on this star 0.9984, above the threshold for a clear location (about 0.9933). ([source](record/finding_sources.json))
- TIC 97797589.91, [AClaybrook/tess-planet-candidates](<https://github.com/AClaybrook/tess-planet-candidates/blob/c65bb2bb74a0/data/candidates.json>) (2 findings, one shown): `nfpp` = 0.00105 (chance of a nearby source), above my limit of 0.001. ([source](record/finding_sources.json))
- TIC 97797589.91, [eumemic/exoplanets](<https://github.com/eumemic/exoplanets/blob/e2eee928fd62/validation/gaia_companion_limits.csv>): chance of another cause 0.021, above my limit of 0.015. `NFPP` = 0.0013 (chance of a nearby source), above my limit of 0.001. ([source](record/finding_sources.json))

TIC 97797589.91 — 22 more findings (10 works) could count against it: the chance of another cause, the place of the dip, neighbouring stars and the strength of the signal. My own measurements answer each one. Signal above the noise 12.34 sigma, above my limit of 7 sigma. 3 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic), Gemini (Google) and Codex (OpenAI) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/4209a4bd0966/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-97797589.json](TIC-97797589.json).
- Public light-curve file list: [TIC-97797589_light-curve-files.csv](TIC-97797589_light-curve-files.csv).
- Folded light and transit tables: [TIC-97797589.91_transit_folded_light.csv](TIC-97797589.91_transit_folded_light.csv) (the numbers of the picture), [TIC-97797589.91_folded-light.csv](TIC-97797589.91_folded-light.csv), [TIC-97797589.91_transits.csv](TIC-97797589.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/4209a4bd0966/src/astronomy/again.py) (`python3 ../../programs/4209a4bd0966/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/4209a4bd0966/src/astronomy/twice.py --odds .` (or [twice](../../programs/4209a4bd0966/tools/twice)).
- Star identifiers: TIC 97797589, Gaia DR3 and DR4 5602745568751486592, 2MASS J07094859-3350596, WISE J070948.59-335059.7, APASS 15331960.
- Alternate spellings: TIC-97797589, TIC97797589.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-02: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
