# EPIC 246362870.01: a statistically validated planet, 2.7 Earth radii, 4.0383 days (TIC 38270198)

> Updated on 2027-01-01: corrected who first listed the signal.

EPIC 246362870.01 is a statistically validated planet around EPIC 246362870 (TIC 38270198), 254 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 246362870.01 | 4.03833 | 2.73 | 2.1 % | 0.84 % | 0.41 % | validated |

![Folded light and single transits of EPIC 246362870.01, period 4.03833 days](EPIC-246362870.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 246362870.01 was first listed by Vidar87 on Zooniverse on 2018-01-19 (UTC, https://www.zooniverse.org/projects/ianc2/exoplanet-explorers/talk/821/320198?comment=767330); newly validated here. Also listed by Zink et al. 2019, 2019-03-01 (UTC); Dattilo et al. 2019, 2019-03-25 (UTC).

A search of 50 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). OpenAlex, Semantic Scholar, ESO and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- K2 recorded 17 usable dips for EPIC 246362870.01 (period 4.03833 days). TESS could not show their recurrence. I left out 4 K2 measurements because extra light across the whole image added more brightness inside the star's patch than one dip can bear.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.41 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.1 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- EPIC 246362870.01, [ExoFOP-K2 observing note 30273 (2018)](<https://exofop.ipac.caltech.edu/tess/edit_obsnotes.php?id=38270198>): “Possibly Planetary Candidate or Eclipsing Binary” (note 30273). ([source](record/finding_sources.json))
- What I measure for EPIC 246362870.01: Gaia motion error for one star 1.003, below my limit of 1.4. No individual speeds in the record. Difference between odd and even dips 0.06538 sigma, below my limit of 5 sigma. Strongest second dip 2.933 sigma. ([source](record/finding_sources.json))

EPIC 246362870.01 — I found 8 other entries. None raises a further objection. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-246362870_TIC-38270198.json](EPIC-246362870_TIC-38270198.json).
- Public light-curve file list: [EPIC-246362870_TIC-38270198_light-curve-files.csv](EPIC-246362870_TIC-38270198_light-curve-files.csv).
- Folded light and transit tables: [EPIC-246362870.01_transit_folded_light.csv](EPIC-246362870.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-246362870.01_folded-light.csv](EPIC-246362870.01_folded-light.csv), [EPIC-246362870.01_transits.csv](EPIC-246362870.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 246362870, TIC 38270198, Gaia DR3 and DR4 2649183351986561280, 2MASS J22575109-0149109, WISE J225751.09-014911.1.
- Alternate spellings: EPIC-246362870, EPIC246362870, TIC-38270198, TIC38270198.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: corrected who first listed the signal; said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
