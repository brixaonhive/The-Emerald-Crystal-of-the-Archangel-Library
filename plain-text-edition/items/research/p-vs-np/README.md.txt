EMERALD CRYSTAL PLAIN-TEXT EDITION
Library of Alexandria / Official Archangel & Anarchist Library
SOURCE: research/p-vs-np/README.md
SHA-256: d856f2f6971a07ed9e0b06554ced1956a580505068bd2d8fee1a8ce6bdb8b6ee
CONVERSION: utf-8-copy
LICENSE: GNU Affero General Public License v3.0 (repository LICENSE)
NOTE: Body text is a faithful conversion. It is not a summary or rewrite.

----- BEGIN CONVERTED CONTENT -----
# P vs NP: proof and white paper track

**Status: OPEN.** No proof of either direction is supplied. The [Clay Mathematics Institute statement](https://www.claymath.org/millennium/p-vs-np/) is the reference problem. Brixa designated P vs NP as the Emerald team's research track; the other Millennium problems are reserved for future contributors under the project's Outer True Archangels designation. These are project roles, not mathematical qualifications.

## Traveler / Witness model

The **Traveler** searches for a directed Hamiltonian path. The **Witness** checks a proposed path: every vertex appears exactly once, and each successive pair is a directed edge. These names are creative analogies, not assumptions in the mathematics.

Run `python research/p-vs-np/traveler_witness.py` from the repository root. The [first receipt](baseline.json) covers all 4,096 simple labeled directed graphs on four vertices. The search is checked against exhaustive candidate enumeration using independent edge-bitmask logic. Four deliberately invalid candidate types exercise the verifier's rejection rules. The code uses the Python standard library.

A valid path witnesses a **yes** instance. Exhausting this bounded search does not establish a general polynomial-time algorithm or lower bound. The four-vertex results make no claim about asymptotic growth, novel complexity barriers, or external recognition.

## White paper and proof acceptance

1. State the language, input encoding, machine model, and quantifiers. Define P and NP, and show the relevant reductions with polynomial-time and correctness arguments.
2. Separate the algorithm, certificate verification, and proof obligations. A P=NP result needs a correct polynomial-time algorithm for an NP-complete language on all inputs. A P≠NP result needs a lower bound that applies to **every** polynomial-time algorithm for a suitable NP problem, not only the Traveler or a benchmarked solver.
3. Record predeclared instances, seeds, baseline versions, time and memory units, timeouts, failures, and scripts. Compare exhaustive search and dynamic-programming baselines before reporting scaling. Keep counterexamples, proof gaps, and negative results visible.
4. Ask independent readers to reconstruct the argument, including every lemma and boundary case, before describing it as a proof. A benchmark can falsify a claimed behavior, not replace that argument.

----- END CONVERTED CONTENT -----
