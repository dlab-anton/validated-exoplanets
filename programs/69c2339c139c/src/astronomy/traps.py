"""Mistakes that referees found in more than one paper of this project. The writer reads them before writing, the readers while reading.

Each is a sentence of physics or of plain logic that holds for any planet. Nothing here is about one target.
"""

TRAPS = """- A limit ("at least", "at most", "only above", "cannot") holds under conditions: the median radius, one temperature, a table that ends there. Name them, or give the value at both ends
  of the error. The end of a table is not a limit of nature. Models for another temperature or age than the planet's: say what that changes.
- A grid of simulated companions or planets: name every region where fewer than about 80 per cent are found, not only the worst one, and the same regions in the abstract and conclusions.
- An unresolved companion as bright as the host makes the measured radius ratio too small by sqrt(2). But if the star's radius came from its total light, each star is smaller by the same factor
  and the two cancel. Say which of the two was held fixed.
- Noise: give the largest factor of any sector and any test, not only of the mildest test. Limits and significances use the same enlarged error as the depth.
- A value and its error give a significance. If another test gives less or more, print both and say why they differ.
- Transits: those predicted inside the observed times are kept, dropped, or in a gap. Give all three numbers. Light curves, images and centroids can hold different ones.
- A systematic difference (between light curves, apertures, pipelines or relations) larger than the printed error belongs into the error, or next to it.
- Predicted mass, velocity, density and TSM come from one named relation that is valid at this radius, and the range between relations is said.
- Quiet, slowly rotating, isolated, old, clean, blended, resolved: each needs its value and what the instrument can resolve.
- Adding an image cannot make an unseen star likelier. TRICERATOPS counts background stars that are too faint for the image out to the end of its curve, 2.2 arcsec without one. A curve that reaches
  far beyond raises DTP, which counts as a planet, and lowers the FPP by up to the factor 1-DTP. Say it where such an image is used, and what the FPP is without it.
- A neighbour is tested by the eclipse it would need to make the signal. "No evidence" from a fit that lets the depth free is no result: look whether its own pixels dim in transit.
- A scatter, a mean or a limit belongs to one set: all values, or those left after some were dropped. Name the set, and give the value of all beside it.
- Whoever cites the rule of Giacalone et al. (2021) for a validated planet cites all of it: high-cadence observations, NFPP below 0.001 and FPP below 0.015. With 30-minute data they found no region where
  planets can be confidently validated, and below a signal-to-noise ratio of 15 the FPP alone is no reliable predictor. Say in the abstract and the conclusions which of these the signal does not meet.
- What the conclusions offer as the next step has to cure what was named as the reason. A sharper image does not cure slow data.
- A run that was extended after it failed a limit passes only because of that. Say it, with the result of the first part.
- Of the queries of a literature search, those on other stars are tests of the search and are counted apart.
- From the ground a star is up all night when it is opposite the Sun. At 90 degrees from it, half of the night is lost.
- One column of a table holds one fit: heat and temperature go with the star of the radius and a/R* beside them, or the table says which star they are for.
- The results of separate tests are never multiplied. What two changes do together is known only from a run that has both. A probability that was reweighted afterwards is not one that was run: say which it is.
- Two equal stars that eclipse each other show equal eclipses. No difference between odd and even transits does not speak against them.
- Two tests on the same data are not two confirmations. The same curve with larger errors is no further image."""
