# TOI-1449: 2 statistically validated planets, .01 (21.3886 days), .91 (38.7492 days) (TIC 356158613)

> Updated on 2026-12-29: added earlier doubt notes and measurements for TOI-1449.01.

> Updated on 2026-12-31: checked candidate listings, known planets and dip descriptions.

> Updated on 2027-01-02: corrected who first listed the signal.

TOI-1449 (KIC 4605317, TIC 356158613), 56 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-1449.01 | 21.38863 | 2.62 | 3.3 % | 0.32 % | 0.22 % | validated |
| TOI-1449.91 | 38.74922 | 2.42 | 4.9 % | 0.29 % | 0.27 % | validated |

![Folded light and single transits of TOI-1449.01, period 21.38863 days](TOI-1449.01_transit.svg)

![Folded light and single transits of TOI-1449.91, period 38.74922 days](TOI-1449.91_transit.svg)

## Who found it

- In the lists I searched, TOI-1449.01 was first listed by TESS project on 2019-11-14.
- In the lists I searched, TOI-1449.91 was first listed by theosteige/astra-exoplanets on GitHub on 2026-12-13 (UTC); newly validated here.

A search of 50 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28. AI readers also checked 17 earlier works for this signal, notably [zenodo:25446285](https://zenodo.org/records/25446286), [github:mariyaholic/ad_astra](https://github.com/mariyaholic/ad_astra/blob/f22b96861b596d63ea79453c6cdeea85bc05b2b2/reports/handback-cloud-e883ab42112673d8/REPORT.md), and found no prior validation.

## Why these pass as planets

- Public TESS light curves show 8 dips of TOI-1449.01 (21.38863 days) and 3 dips of TOI-1449.91 (38.74922 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images rule out most nearby stars as the source of the dips: 279 of 284 for .01 and 278 of 285 for .91. The false-positive probability counts the others.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.22 percent and 0.27 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .01: with public TRICERATOPS alone it would not pass (3.3 % and 1.46 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- For .91: with public TRICERATOPS alone it would not pass (4.9 % and 3.6 % for a neighbouring star); pixel images that exclude neighbouring stars bring it down.

## What others doubted, and what I found

- For TOI-1449.01, [TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286) (2026-12-20) noted: low score for this star as the source, from two sectors. I measure on-target probability 0.8118, nearby false-positive probability 1.1e-12 (`planet_01.json; fpp_01.json`). This answers it.
- For TOI-1449.01, [Burt et al. (2025)](https://zenodo.org/records/15660705) noted: TESS follow-up observers listed it as a false alarm in the May 2025 snapshot. The later TESS sectors 14-84 pipeline search lists it as a candidate again and I measure 8 dips at 21.38863 days.
- For TOI-1449.01, [Turtelboom et al. (2025)](https://doi.org/10.3847/1538-3881/adcd71) noted: it had only one transit-like event and was retired as a false alarm. The later TESS sectors 14-84 pipeline search lists it as a candidate again and I measure 8 dips at 21.38863 days.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/4a8a563e39dd/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-1449_TIC-356158613.json](TOI-1449_TIC-356158613.json).
- Public light-curve file list: [TOI-1449_TIC-356158613_light-curve-files.csv](TOI-1449_TIC-356158613_light-curve-files.csv).
- Folded light and transit tables: [TOI-1449.01_transit_folded_light.csv](TOI-1449.01_transit_folded_light.csv) (the numbers of the picture), [TOI-1449.01_folded-light.csv](TOI-1449.01_folded-light.csv), [TOI-1449.01_transits.csv](TOI-1449.01_transits.csv), [TOI-1449.91_transit_folded_light.csv](TOI-1449.91_transit_folded_light.csv) (the numbers of the picture), [TOI-1449.91_folded-light.csv](TOI-1449.91_folded-light.csv), [TOI-1449.91_transits.csv](TOI-1449.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/4a8a563e39dd/src/astronomy/again.py) (`python3 ../../programs/4a8a563e39dd/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/4a8a563e39dd/src/astronomy/twice.py --odds .` (or [twice](../../programs/4a8a563e39dd/tools/twice)).
- Star identifiers: TOI-1449, KIC 4605317, TIC 356158613, Gaia DR3 and DR4 2074007615247380096, 2MASS J20024988+3940053.
- Alternate spellings: TOI1449, KIC-4605317, KIC4605317, TIC-356158613, TIC356158613.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 6, updated 2027-01-02: corrected who first listed the signal. Earlier versions remain in the repository log.
