# Third-party code, tables, data, and licences

The programs of this repository are licensed under the **MIT License** (`LICENSE`).
Published results (tables, plots, star pages, batch papers, and records in the findings repository) are licensed under **Creative Commons Attribution 4.0 International (CC BY 4.0)**.
Third-party code, model tables, catalogues, fonts, and public archive data keep their own licences and credits:

| What | Where | Source | Licence / Terms |
|---|---|---|---|
| Planet and eclipsing-binary likelihoods (rewritten for vectorized batches) | `src/astronomy/fpp.py`, `src/astronomy/fpp_kernels.c` | TRICERATOPS 1.1.0, Giacalone et al. (2021), doi:10.3847/1538-3881/abc6af, https://github.com/stevengiacalone/triceratops | MIT License, Copyright (c) 2020 stevengiacalone |
| Unseen-companion RUWE and contrast tables | `src/astronomy/unseen.json` | MOLUSC, Wood, Mann & Kraus (2021), doi:10.3847/1538-3881/ac0ae9, https://github.com/woodml/MOLUSC | MIT License, Copyright (c) 2021 Mackenna L. Wood |
| Limb-darkening tables | `src/astronomy/limb.json` | Claret (2017), doi:10.1051/0004-6361/201629705; Claret & Bloemen (2011), doi:10.1051/0004-6361/201116451; via VizieR (CDS, Strasbourg) | Published factual tables; free for scientific use with citation to authors and VizieR |
| Others' refereed false-positive odds and vetting scores (14 tables) | `src/astronomy/viz_odds.csv.gz`; each table's address, SHA-256, paper and DOI stand in its first lines | Kunimoto et al. (2025), Giacalone et al. (2021), Valizadegan et al. (2023, 2025), Morton et al. (2016), Crossfield et al. (2016), Mayo et al. (2018), Livingston et al. (2018a, 2018b); via VizieR (CDS, Strasbourg) | Published factual tables, "Refer to CDS usage" (https://cds.unistra.fr/legals/); not under the MIT License. Cite the paper of each table and CDS/VizieR |
| Occurrence rates by planet size and period | `src/astronomy/hsu2019.csv` | Hsu et al. (2019), AJ 158, 109, Table 2, doi:10.3847/1538-3881/ab31ab | Published factual table; cite the authors |
| Multi-planet period-ratio histogram | `src/astronomy/pairs_kepler.json` | Kepler cumulative table at the NASA Exoplanet Archive | Public domain (NASA/Caltech); cite the NASA Exoplanet Archive |
| Space-telescope light curves and pixel files (referenced by URL + SHA-256, not bundled) | `record/data.json`, folded curves in star folders | NASA TESS, Kepler, and K2 missions via MAST (STScI) | Public data; cite the missions and MAST |
| Gaia DR3/DR4 star tables, neighbour lists, background stars, and Gaia DR4 epoch astrometry | `record/catalogues.json`, `record/*_neighbours.csv`, `record/background.csv.gz`, `record/gaia_dr4_epoch_astrometry.fits.gz` | European Space Agency (ESA) mission Gaia, processed by DPAC (https://www.cosmos.esa.int/web/gaia/dpac/consortium) | Public ESA/Gaia/DPAC data; credit ESA/Gaia/DPAC |
| Typeset fonts embedded in compiled batch PDF | `validated_exoplanets_batch_*_overview.pdf` | Computer Modern / Latin Modern (TeX standard `article` class) | LPPL / GUST Font License (permits PDF embedding and CC BY 4.0 distribution) |

## Left out of redistributed bundles (fetched or installed separately)

- **`askully-logo.png`** (from https://askully.org/static/img/askully-logo.png): third-party site logo with no explicit MIT or CC BY 4.0 redistribution licence. It is **omitted** from `autolab-public` and `findings/programs/`; `batch.py` fetches it on demand when compiling an Askully v3 PDF and falls back to the text-only footer when offline.
- **External Python runtime packages** (not copied here; installed separately via `python-measure.txt` and `python-fpp.txt`): NumPy, SciPy, Astropy, and pandas (BSD-3-Clause); TRICERATOPS (MIT); and PyTransit (GNU GPL v2), which TRICERATOPS imports for transit modeling. MIT is compatible with calling these packages at runtime; anyone distributing a binary bundle containing PyTransit itself must follow the GPL for that bundle.

The text of the MIT License (which also governs TRICERATOPS and MOLUSC with the copyright holders listed above) stands in `LICENSE`.
