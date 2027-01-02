# EPIC 212717592.92: a statistically validated planet, 2.1 Earth radii, 21.1238 days (TIC 772944)

EPIC 212717592.92 is a statistically validated planet around EPIC 212717592 (TIC 772944), 487 parsecs away, tested with public data from K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 212717592.92 | 21.12382 | 2.09 | 4 % | 1.9 % | 1.2 % | validated |

![Folded light and single transits of EPIC 212717592.92, period 21.12382 days](EPIC-212717592.92_transit.svg)

## Who found it

- In the lists I searched, EPIC 212717592.92 was first listed by the Marion Survey (Jason Peyton) on GitHub on 2026-12-25 (UTC); newly validated here.

A search of 45 public lists and archives on 2026-12-31 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). OpenAlex, HAL, NASA Technical Reports Server, DataCite, Europe PMC, Semantic Scholar, ESO, DACE and Gemini did not answer on 2026-12-31.

## Why it passes as a planet

- Public K2 light curves show 3 repeating dips of EPIC 212717592.92 every 21.12382 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1.2 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (4 %); Gaia's limits on unseen companions bring it down.
- EPIC 212717592.92 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found


EPIC 212717592.92 — 5 more findings (3 works) could count against it: the chance of another cause. My own measurements answer each one. Chance of another cause 1.209%, below my limit of 1.5%. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic), Gemini (Google) and Codex (OpenAI) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/4209a4bd0966/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-212717592_TIC-772944.json](EPIC-212717592_TIC-772944.json).
- Public light-curve file list: [EPIC-212717592_TIC-772944_light-curve-files.csv](EPIC-212717592_TIC-772944_light-curve-files.csv).
- Folded light and transit tables: [EPIC-212717592.92_transit_folded_light.csv](EPIC-212717592.92_transit_folded_light.csv) (the numbers of the picture), [EPIC-212717592.92_folded-light.csv](EPIC-212717592.92_folded-light.csv), [EPIC-212717592.92_transits.csv](EPIC-212717592.92_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/4209a4bd0966/src/astronomy/again.py) (`python3 ../../programs/4209a4bd0966/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/4209a4bd0966/src/astronomy/twice.py --odds .` (or [twice](../../programs/4209a4bd0966/tools/twice)).
- Star identifiers: EPIC 212717592, TIC 772944, Gaia DR3 and DR4 3618556096304476928, 2MASS J13415693-0749279, WISE J134156.91-074928.3.
- Alternate spellings: EPIC-212717592, EPIC212717592, TIC-772944, TIC772944.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-02: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
