# Total domination and edge neighborhoods in the complement

Verification code for the preprint by **Qirui Zhu and Jiayuan Wang** on [Graffiti.pc conjecture 305](https://www.uhd.edu/academics/sciences/mathematics-statistics/wowii/files/wowiiaii.pdf#page=179). The proofs in the paper are analytic. These programs check finite cases and exercise the constructions used in the proof.

## Reproduce the checks

Use CPython 3.10 or later, with no extra packages, network access or input files. In this directory run

```sh
python -O reproduce.py
```

This runs both programs, compares their output with [expected.txt](expected.txt), then injects a fault and requires its detection. A full run on the original test machine took under a minute. For a quick check or for separate runs use

```sh
python -O verify.py --max-n 5
python -O verify.py
python -O structural.py
```

An intentional failure is available with `python -O verify.py --max-n 3 --corrupt`. It flips a bit in the entry for the complete graph of order three. Expect exit code 1 and a mismatch. The checks use explicit exceptions and still run with optimization enabled.

## What is being tested?

Let $G$ be a finite simple connected graph of order $n\ge 3$ and $H=\overline{G}$. For noncomplete $G$, put

$$
q=\max_{uv\in E(H)} |N_H(u)\cup N_H(v)|,\qquad d=\Delta(H).
$$

Both endpoints belong to the union. A total dominating set must contain a neighbor of every vertex, including each member of the set. Its minimum size is $\gamma_t(G)$. For a complete graph the edge maximum is undefined. We check only that its total domination number is two.

* The original bound is $\gamma_t(G)\le\lceil2q/3\rceil$. Equality holds exactly when $q\le3$, $G$ is a 5-cycle or a 6-cycle, or $G$ is the 2-corona of a connected graph on at least two vertices. A 2-corona attaches a separate path of length two at every vertex.
* The floor bound holds except for $q=2$ and the 5-cycle. When $q<n$, the programs also check $\gamma_t(G)\le q-d+1$ and, with those same exceptions, $\gamma_t(G)\le\lceil q/2\rceil$.

### Enumeration

[verify.py](verify.py) considers every labeled simple graph on 3 to 7 vertices. It finds 1,893,725 connected noncomplete graphs. The first implementation loops over edge masks, constructs complements and searches increasing subset sizes. The second recursively adjoins a vertex with every possible neighborhood, intersects bit sets of admissible subsets, and calculates $q$ by subtracting the least common-neighbor count of a nonedge from $n$. It checks every key exactly once. The implementations compare connectivity and the resulting parameters on each graph. The first implementation alone tests the structural equality characterization.

For each order, the SHA-256 digest covers one byte per graph, in increasing order of edge masks. Bit zero is edge (0,1), followed by other pairs in lexicographic order. The byte is 0 for a disconnected graph, 2 for a complete graph and `64*(gamma-2) + 8*q + d` otherwise. The encoding is specific to this range. The columns headed `q=n`, `q<n` and `original_equality` exclude complete graphs.

### Structural tests

[structural.py](structural.py) branches on a neighbor of an uncovered vertex and memoizes the remaining uncovered set. It tests all 43 connected labeled base graphs of orders two to four, their 2-coronas and 2,181 individual edge additions. The last 23 tests take one representative for each matching size in the exceptional covering configuration for $2\le d\le8$. They are selected examples through order 17, not an enumeration of that range.

## Provenance and license

OpenAI Codex generated the verification programs and assisted with documentation and testing. The two authors independently checked the mathematical proof. This repository makes no claim of independent human code review. The programs share Python and the graph-label convention. No finite test establishes the general theorem.

This repository is distributed under the [MIT license](LICENSE). The preprint and its LaTeX source are distributed separately under CC BY 4.0.
