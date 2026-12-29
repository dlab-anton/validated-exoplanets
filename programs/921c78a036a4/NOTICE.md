# What comes from others

The programs of this repository are under the licence in `LICENSE`. Parts and tables of others keep theirs.

| What | Where | From | Terms |
|---|---|---|---|
| The likelihoods of a planet and of a pair of stars, written anew for many systems at once, and the steps that they replace | `src/astronomy/fpp.py` (`planets`, `binaries`, `table`, `loaded`) | TRICERATOPS 1.1.0, Giacalone et al. 2021, doi:10.3847/1538-3881/abc6af | MIT, Copyright (c) 2020 stevengiacalone |
| The scatter of the path of a star with an unseen companion (`ruwe`), and what images show | `src/astronomy/unseen.json` | MOLUSC, Wood, Mann & Kraus 2021, doi:10.3847/1538-3881/ac0ae9 | MIT, Copyright (c) 2021 Mackenna L. Wood |
| Limb darkening | `src/astronomy/limb.json` | Claret 2017, doi:10.1051/0004-6361/201629705; Claret & Bloemen 2011, doi:10.1051/0004-6361/201116451; through VizieR (CDS, Strasbourg) | free for scientific use, cite the authors and VizieR |
| How often planets of each size and period are found | `src/astronomy/hsu2019.csv` | Hsu et al. 2019, doi:10.3847/1538-3881/ab31ab, table 2 | numbers of a published table, cite the authors |
| Periods of planets of one star | `src/astronomy/pairs_kepler.json` | the list of Kepler at the NASA Exoplanet Archive, counted here | public, cite the archive |

Programs that are started or loaded and are not part of this repository: NumPy, SciPy and Astropy (BSD), TRICERATOPS (MIT), and PyTransit (GNU GPL 2), which TRICERATOPS uses for its transit model. None of their files is copied here. MIT goes together with all of them; whoever hands on a bundle that contains PyTransit itself has to keep the terms of the GPL for that bundle.

The text of the MIT licence, which holds for TRICERATOPS and MOLUSC with the names above, stands in `LICENSE`.
