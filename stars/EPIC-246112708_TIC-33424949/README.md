# EPIC 246112708.91: a statistically validated planet, 1.9 Earth radii, 10.6783 days (TIC 33424949)

EPIC 246112708.91 is a statistically validated planet around EPIC 246112708 (TIC 33424949), 235 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 246112708.91 | 10.67826 | 1.86 | 5.4 % | 1.6 % | 0.76 % | validated |

![Folded light and single transits of EPIC 246112708.91, period 10.67826 days](EPIC-246112708.91_transit.svg)

## Who found it

- In the lists I searched, EPIC 246112708.91 was first listed by maddendd on Zooniverse on 2018-01-17 (UTC, https://www.zooniverse.org/projects/ianc2/exoplanet-explorers/talk/785/523552?comment=869263); newly validated here. Also listed by the Marion Survey (Jason Peyton) on GitHub, 2026-12-25 (UTC).

A search of 45 public lists and archives on 2027-01-01 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, HAL, NASA Technical Reports Server, DataCite, Europe PMC, Semantic Scholar, ESO, DACE and Gemini did not answer on 2027-01-01.

## Why it passes as a planet

- K2 recorded 8 usable dips for EPIC 246112708.91 (period 10.67826 days). TESS could not show their recurrence. I left out 6 K2 measurements because extra light across the whole image added more brightness inside the star's patch than one dip can bear.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.76 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (5.4 % and 1.1 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- EPIC 246112708.91 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found


EPIC 246112708.91 — 4 more findings (1 work) could count against it: the chance of another cause and the shape of the dip. My own measurements answer each one. Chance of another cause 0.7581%, below my limit of 1.5%. Difference between odd and even dips 0.172 sigma, below my limit of 5 sigma. Strongest second dip 4.786 sigma. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-246112708_TIC-33424949.json](EPIC-246112708_TIC-33424949.json).
- Public light-curve file list: [EPIC-246112708_TIC-33424949_light-curve-files.csv](EPIC-246112708_TIC-33424949_light-curve-files.csv).
- Folded light and transit tables: [EPIC-246112708.91_transit_folded_light.csv](EPIC-246112708.91_transit_folded_light.csv) (the numbers of the picture), [EPIC-246112708.91_folded-light.csv](EPIC-246112708.91_folded-light.csv), [EPIC-246112708.91_transits.csv](EPIC-246112708.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 246112708, TIC 33424949, Gaia DR3 and DR4 2610668799695605888, 2MASS J22594024-0651382, WISE J225940.21-065138.3.
- Alternate spellings: EPIC-246112708, EPIC246112708, TIC-33424949, TIC33424949.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
