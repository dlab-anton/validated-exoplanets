# Turnstone

Statistical validation of transiting planets from public light.

From the name of a star to an answer: is this signal a planet? Programs fetch the public data, measure the transits, look at every neighbour, work out how likely another cause is, decide by fixed rules, and write a short paper with everything needed to check it. No model decides anything, and no number is typed.

It works for transit signals of TESS, Kepler and K2. A person can use it, and so can an agent (`skills/`).

## Start

The command is `./autolab`, the working name of the program.

```sh
./autolab setup --name "Your Name" --orcid 0000-0000-0000-0000 --findings https://github.com/you/findings    # what the pages will say, kept in ~/.config/autolab
./autolab setup --pythons                                      # one command: builds both pinned Python 3.12 environments, about 2 GB
./autolab setup                                                # what is ready and what is missing
./autolab pipe TOI-1694 stars/toi1694                          # one star, some 20 to 60 minutes (set AUTOLAB_WORKERS=2 to cap processes)
./autolab pipe stars/toi1694                                   # where it stands
```

Linux with Python 3.12 (`python3.12-venv`, `uv`, or `virtualenv` on Debian/Ubuntu; NumPy 1.26, which TRICERATOPS needs, has no wheels for newer Pythons), `gcc`, `git`, `tectonic` and poppler (`pdftotext`, `pdftoppm`). The search for the periods (`explain`) needs a processor with AVX-512. Without it, it is far slower and can stop with an error; the odds and the rules do not need it. The first search for earlier work fills a library of tables in `~/.cache/autolab/prior` (or `.local/prior` inside a git checkout), which takes hours and about 10 GB. After that it is quick.

## What comes out

`stars/toi1694/verdict.json` has every rule with its state and the reason:

| | |
|---|---|
| VALIDATED | every rule holds |
| CANDIDATE | nothing speaks against a planet, but a rule does not hold or could not be tested. It says which |
| FALSE POSITIVE | the data show another cause |
| UNDECIDED | a step is missing |

`paper/paper.pdf` is a draft of at most five pages, and `paper/repository` holds the data, the results, the programs and the reasons. A draft is not a result that anybody has checked: read it, and have somebody else read it, before you show it around.

## How it decides

Every limit is that of a published validation, and `src/astronomy/basis.json` names the paper and the place. `tools/basis fetch` brings those papers, `tools/basis check` asks them whether they really say so.

A test that was not done never counts as passed. An archive that did not answer is not an archive that knows nothing: the star waits, and `tools/todo` lists what is open.

**What it cannot do.** It measures no mass. Validated means that every other cause we know is very unlikely, and some validated planets have turned out to be something else. It does not search for new signals yet. Signals larger than 8 Earth radii need a limit on their mass, whatever the odds say.

## Can you trust a result?

* Data from outside come in through one gate (`tools/archives`). It takes nothing that is not whole, and once a day it asks each archive something whose answer is known.
* `tools/issues RECORD` is the ledger of everything that is not as it should be: what it means for the verdict, who deals with it, and how it was settled. A kind of trouble that nobody has thought of is open until somebody has.
* `tools/again REPOSITORY` works out every number of a finished package from its own files, in a second, with Python alone.
* `tools/twice RECORD` brings everything from the archives once more, measures again, and compares.
* `tools/pick --exam 12 --out exam.csv` draws settled planets and settled false alarms by lot. `tools/many exam.csv exam --even-so` judges them as if nobody knew.

* `tools/twice stars/STAR` does the same for a star of a public repository, from the archives on, with the programs that made its numbers. That is the way for whoever doubts a result.
* Numbers that had to be measured, for example how often a period is wrong although the program is sure of it, have their scripts, plans and recorded results in `laws/`, and so do the exams that the programs took. Not every folder in `laws/` can be re-run from the bundled files alone (raw archive downloads or private training sets are not bundled); `laws/README.md` says for each one whether it can be run here or carries its recorded result only. A repository of findings carries the same folder.

## Keeping what you find

`autolab setup --new-findings FOLDER` makes a repository of your own on your computer: one folder for each star with a page, the numbers, a picture, each rule with its source, and all that others need to check it; a table; and a log that only grows. Author, licence and address come from `autolab setup`.

`tools/ready` keeps one table of what is ready and what is still missing. `tools/findings put` takes over what is ready, `tools/findings batch` freezes what is new into a package for Zenodo and one page for Skydex, and `withdraw` and `correct` mend what turned out wrong without deleting anything. Nothing goes to GitHub, Zenodo or anywhere else before you have said so twice: once for the kind of step (`autolab setup --publish-planets yes`, `--publish-batches yes`), and once for the thing itself. `skills/autolab-publish` has the whole way.

## Many stars

`tools/pick` lists candidates that are worth it, `tools/many LIST.csv FOLDER` runs them, `tools/ask FOLDER "select ..."` answers questions over all of them in SQL. `tools/afar` lets other computers help with the odds, but only after they have given the same numbers as yours.

## Changing it

A rule has a source, a program has a test, and a mistake that was found once becomes a test with that star in it. In the full program release (which includes `tests/` and `skills/`), run the tests with `for t in tests/test_*.py; do python3 -IBS $t; done`; those for `measure` and `fpp` need the Pythons that `tools/setup` names. Compact copies inside `programs/` of a findings repository omit `tests/` and `skills/`. [RECORD.md](RECORD.md) says what each step reads and writes.

## Terms

The programs are under the licence in `LICENSE`. `NOTICE.md` names the parts and tables of others and their terms.
