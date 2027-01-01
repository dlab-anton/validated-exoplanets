# KOI-1420.01: a statistically validated planet, 4.4 Earth radii, 13.3515 days (TIC 267749287)

> Updated on 2026-12-31: corrected what other works say about the signal.

KOI-1420.01 is a statistically validated planet around KOI-1420 (KIC 11026304, TIC 267749287), 764 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), Kepler and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| KOI-1420.01 | 13.35152 | 4.35 | 2.4 % | 0.62 % | 0.37 % | validated |

![Folded light and single transits of KOI-1420.01, period 13.35152 days](KOI-1420.01_transit.svg)

## Who found it

- In the lists I searched, KOI-1420.01 was first listed by Kepler project.

A search of 53 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Kepler recorded 67 usable dips for KOI-1420.01 (period 13.35152 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in Kepler light, 2 of 1343 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.37 percent. All 25 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.4 %); Gaia's limits on unseen companions bring it down.
- One list names a star 3.52 arcsec away, 5.5 mag fainter in J ([source](https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/AJ/153/71/table8)). I added it to the odds as a possible source. The measured place of the lost light argues against it (relative weight 0.015).

## What others doubted, and what I found

- KOI-1420.01, [Testing near-perfect orbital alignment in Kepler triples](https://zenodo.org/records/25399137), [False Perfection in Exoplanet Habitability Classification](https://zenodo.org/records/25290507): one Kepler measure puts the dip 2.16 arcseconds off, another puts it on the star.
- KOI-1420.01, [A synthetic classifier of Kepler candidates](https://zenodo.org/records/20557165): the score for a planet is low or unsure.
- KOI-1420.01, [Validated, Not Confirmed](https://zenodo.org/records/23751525), [Morton et al. (2016)](https://ui.adsabs.harvard.edu/abs/2016ApJ...822...86M): they give a false-positive probability of 0.02 percent and keep it a candidate.
- KOI-1420.01, [A calibrated regression on Kepler candidates](https://zenodo.org/records/25624622): their regression gives a planet probability of 0.5444, in its uncertain range.
- KOI-1420.01, [The Kepler project's own table](https://exoplanetarchive.ipac.caltech.edu/docs/API_kepcandidate_columns.html), [Planetary candidates observed by Kepler VII. The (2016)](https://ui.adsabs.harvard.edu/abs/2016ApJS..224...12C): a Kepler note says the dip lies off the catalogue position of the star.
- KOI-1420.01, [The Kepler follow-up observation program. I. A (2017)](https://ui.adsabs.harvard.edu/abs/2017AJ....153...71F): a companion star 5.467 magnitudes fainter lies 3.517 arcseconds away.
- KOI-1420.01, [The Kepler follow-up observation program. I. A (2017)](https://ui.adsabs.harvard.edu/abs/2017AJ....153...71F), [Furlan et al. (2017)](https://ui.adsabs.harvard.edu/abs/2017AJ....153...71F): one companion star is listed for this host.
- KOI-1420.01, [The Kepler follow-up observation program. I. A (2017)](https://ui.adsabs.harvard.edu/abs/2017AJ....153...71F), [Furlan et al. (2017)](https://ui.adsabs.harvard.edu/abs/2017AJ....153...71F): light of the companion star changes the radius only slightly.
- KOI-1420.01, [The Kepler follow-up observation program. I. A (2017)](https://ui.adsabs.harvard.edu/abs/2017AJ....153...71F), [Furlan et al. (2017)](https://ui.adsabs.harvard.edu/abs/2017AJ....153...71F): if the dip came from the companion star, the radius would be far larger.
- KOI-1420.01, [Identifying Exoplanets with Deep Learning (2025)](https://arxiv.org/abs/2509.04793), [Thomas et al. (2025)](https://arxiv.org/abs/2509.04793): their study puts it in a second tier, for shallow dips or caution flags.
- KOI-1420.01, [The page of the star on ExoFOP](https://exofop.ipac.caltech.edu/tess/target.php?id=267749287), [Furlan et al. (2017)](https://ui.adsabs.harvard.edu/abs/2017AJ....153...71F): a nearby star may add light to the measurement.
- KOI-1420.01, [ExoFOP-Kepler observer](https://exofop.ipac.caltech.edu/tess/edit_obsnotes.php?id=267749287): a possible companion star was seen in infrared images.
- KOI-1420.01, [The Gaia-Kepler stellar properties catalog. II. Planet (2020)](https://ui.adsabs.harvard.edu/abs/2020AJ....160..108B): a companion star seen in images affects the radius.
- KOI-1420.01, [The Washington Double Star Catalog](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=B/wds): a fainter star stands 3.5 arcseconds away.
- What I measure for KOI-1420.01: false-positive probability 0.37 percent, nearby false-positive probability 1.1e-96 percent, on-target probability 1.0000, signal-to-noise 86.7 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [KOI-1420_TIC-267749287.json](KOI-1420_TIC-267749287.json).
- Public light-curve file list: [KOI-1420_TIC-267749287_light-curve-files.csv](KOI-1420_TIC-267749287_light-curve-files.csv).
- Folded light and transit tables: [KOI-1420.01_transit_folded_light.csv](KOI-1420.01_transit_folded_light.csv) (the numbers of the picture), [KOI-1420.01_folded-light.csv](KOI-1420.01_folded-light.csv), [KOI-1420.01_transits.csv](KOI-1420.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: KOI-1420, KIC 11026304, TIC 267749287, Gaia DR3 and DR4 2129476744214357760, 2MASS J19202705+4834400.
- Alternate spellings: KOI1420, KIC-11026304, KIC11026304, TIC-267749287, TIC267749287.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, Kepler and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
