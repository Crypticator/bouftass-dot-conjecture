# The Bouftass–Dot Conjecture

**Double Prime Exchanges and Coverage at the Log-Squared Scale**  
Samir Bouftass, independent researcher · Version 0.5 · English edition

[Read the memoir (PDF)](paper/Bouftass_Dot_Memoir_v0_5_EN.pdf) · [LaTeX source](Bouftass_Dot.tex) · [Data](data/) · [Reproduction instructions](REPRODUCING.md)

## The conjecture

At a prime cut $x$, take distinct odd primes $a_1<a_2\le x<b_1<b_2$. The cost of replacing the two left primes with the two right primes is $d=b_1+b_2-a_1-a_2$.

Does there exist a fixed $C>0$ such that, at every sufficiently large prime cut, every even cost in $[C(\log x)^2,\,2C(\log x)^2]$ is realized by such an exchange? The general conjecture remains open.

## What the memoir establishes

- Exact formulas for the minimum cost, witness counts, and how they change as the cut moves.
- A reproducible computation over 99,901 consecutive cuts and a separate test of 19,551 targets at 60 cuts preceding large gaps.
- On the 19,551-target sample, any eight prime exclusions leave a witness at every target. Nine exclusions eliminate all witnesses at exactly three targets.
- All targets in that sample admit seven pairwise prime-disjoint witnesses, and at one target eight are impossible. Seven is therefore the best uniform guarantee on the sample.

[Fang and Chen (2012), Section 5](https://doi.org/10.4064/aa156-4-5) already use the double exchange. The question posed here is whether these exchanges cover the prescribed moving band at every sufficiently large prime cut.

## Cite and reuse

> Samir Bouftass, *The Bouftass–Dot Conjecture: Double Prime Exchanges and Coverage at the Log-Squared Scale*, version 0.5, English edition, 2026.

See [CITATION.cff](CITATION.cff) for citation metadata and [LICENSES.md](LICENSES.md) for the license split: MIT for code and CC BY 4.0 for the memoir, documentation, and data.
