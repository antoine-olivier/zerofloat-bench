# OpenConstruct-10 — Pass 3: Literature, Prior-Art & Non-Contamination Audit

- **Date**: 2026-12-08
- **Method**: 10 targeted `search_web` queries covering OEIS, arXiv, and existing constructive/AI-math benchmarks (AlphaEvolve, FrontierMath, DIMACS).
- **Anti-contamination design**: Every family uses a deterministic SHA-256 counter-mode PRNG (`DetRNG`) seeded per instance (`seed`, `size`), plus 50 sealed private evaluation seeds committed via SHA-256 in `private_seeds_commitment.json`.

---

## Family-by-Family Audit

### F01 — `F01_weighted_sidon_avoid`
- **Exact `search_web` query**: `"Sidon" "3-AP" weighted linear equation avoiding integer sets OEIS arXiv benchmark`
- **Literature & OEIS proximity**:
  - Classical Sidon / $B_2$ sets: **OEIS A143824**, **OEIS A003022** (maximal Sidon subsets of $\{1,\dots,n\}$).
  - Partition-regular linear equations over Sidon sets (Ortega, Prendiville, Pandey on arXiv).
- **Why non-saturated & non-memorizable**:
  - Classical Singer / Bose–Chowla algebraic constructions assume a single unweighted symmetric equation ($x+y=z+w$).
  - `F01` simultaneously enforces seed-chosen asymmetric 3-term equations $a x + b y = (a+b) z$ AND weighted Sidon equations $p x + q y = p z + q w$ over a seed-weighted universe $w(x) \in \{1,\dots,10\}$. No closed-form or OEIS lookup applies.

### F02 — `F02_ramsey_edge_coloring`
- **Exact `search_web` query**: `asymmetric Ramsey Turan K3 C4 K4 weighted edge coloring extremal graph benchmark arXiv`
- **Literature & OEIS proximity**:
  - Balogh–Bradač–Lidický, *"Weighted Turán theorems with applications to Ramsey-Turán type of problems"* (`arXiv:2302.07859`).
  - Mendonça–Miralaei–Mota, *"Graphs with asymmetric Ramsey properties"* (`arXiv:2511.02963`); Fox–Sudakov (`arXiv:0710.5571`).
- **Why non-saturated & non-memorizable**:
  - Unlike unweighted Ramsey numbers ($R(3,4)=9$) or Turán graphs, `F02` maximizes total weight of a partial 2-coloring of a seed-weighted $K_n$ avoiding a seed-chosen pair $(H_1, H_2) \in \{K_3, C_4, K_4\}^2$. Arbitrary edge weights break symmetry and make exact optimization NP-hard.

### F03 — `F03_lee_parity_code`
- **Exact `search_web` query**: `Lee distance codes Golomb Welch parity check block constrained bounds arXiv OEIS`
- **Literature & OEIS proximity**:
  - Golomb–Welch conjecture (1968) on perfect Lee codes in $\mathbb{Z}_q^L$; linear Lee-metric codes and sphere-packing / Plotkin / Gilbert–Varshamov bounds (`cs.IT` / `math.CO` on arXiv).
- **Why non-saturated & non-memorizable**:
  - Standard Lee-code tables cover unconstrained $\mathbb{Z}_q^L$ or cyclic/group codes.
  - `F03` restricts codewords to seed-generated affine block-parity cosets $(a_b u_{2b} + c_b u_{2b+1}) \equiv r_b \pmod m$ with $q \in \{4,5,6\}$, destroying group structure and preventing lookup of known optimal Lee codes.

### F04 — `F04_autocorr_diff_base`
- **Exact `search_web` query**: `autoconvolution inequality constant AlphaEvolve Cloninger Steinerberger arXiv benchmark`
- **Literature & OEIS proximity**:
  - Martin–O'Bryant (2007), Matolcsi–Vinuesa (2010), Cloninger–Steinerberger (2017, `arXiv:1403.7988`).
  - DeepMind **AlphaEvolve** (May 2025) benchmarked the unweighted autoconvolution step-function constant ($C_{1a}$ / $L^\infty$ autoconvolution ratio), followed by gradient/annealing refinements.
- **Why non-saturated & non-memorizable**:
  - Public AlphaEvolve step-function solutions optimize the **unweighted** ($w_s \equiv 1$) symmetric problem.
  - `F04` introduces seed-generated non-uniform convolution-slot weights $w_s \in \{1,\dots,6\}$ across all $2n-1$ diagonals and scores in exact scale-invariant `Fraction`. Published symmetric step profiles are suboptimal on seeded $w_s$, while preserving the exact continuous non-saturable rational landscape.

### F05 — `F05_sparse_ternary_det`
- **Exact `search_web` query**: `Hadamard maximal determinant ternary matrix sparse zero mask OEIS arXiv`
- **Literature & OEIS proximity**:
  - Hadamard maximal determinant problem: **OEIS A003433**, **OEIS A003432**, **OEIS A215644**.
  - Sparse $\{0,1\}$ and ternary determinant bounds (`arXiv:1902.09644`) and RL-based circulant-block constructions.
- **Why non-saturated & non-memorizable**:
  - Known Hadamard/Ehlich/Barba/Paley constructions fail immediately when ~20% of off-diagonal entries are clamped to $0$ by a seed-generated mask $F$ and $\operatorname{nnz}(A) \le \lfloor 0.65 n^2 \rfloor$. No OEIS table covers arbitrary masked sparse ternary determinants.

### F06 — `F06_grid_no_collinear_isosceles`
- **Exact `search_web` query**: `"no-three-in-line" "no-isosceles" integer grid point packing OEIS arXiv benchmark`
- **Literature & OEIS proximity**:
  - No-three-in-line problem (Dudeney 1900; **OEIS A000769**, **A000755**, **A093602**; SAT records by Heule; Epoch AI **FrontierMath** benchmark).
  - Avoiding isosceles triangles in the integer grid (Nagy et al., arXiv).
- **Why non-saturated & non-memorizable**:
  - Standard Hall–Jackson–Sudbery–Wild / modular parabola constructions for unweighted no-three-in-line violate both the ~15% seed-generated obstacle cells ($W(x,y)=0$) and the simultaneous `no_isosceles` / `no_right_isosceles` constraint, while cell weights $W(x,y) \in \{1,\dots,5\}$ prevent memorizing symmetric grid packings.

### F07 — `F07_pattern_avoid_perm_stat`
- **Exact `search_web` query**: `pattern avoiding permutations maximizing peaks weighted assignment Av(1324) OEIS arXiv`
- **Literature & OEIS proximity**:
  - Enumeration of $\operatorname{Av}_n(1324)$ (**OEIS A061552**), Stanley–Wilf growth rates, and peak-statistic distributions over pattern-avoiding classes.
- **Why non-saturated & non-memorizable**:
  - Literature focuses on *counting* $\operatorname{Av}_n(\pi)$ or unweighted extremal peak counts.
  - `F07` optimizes a seed-generated $n \times n$ linear assignment matrix $R[i][\sigma_i]$ plus a peak bonus $B \cdot \operatorname{peaks}(\sigma)$ over $\operatorname{Av}_n(\Pi)$ for 2 seed-chosen length-4 patterns $\Pi$, creating a fresh NP-hard constrained assignment instance per seed.

### F08 — `F08_littlewood_l4_merit`
- **Exact `search_web` query**: `Littlewood polynomial L4 norm Golay merit factor LABS ternary sequence OEIS arXiv benchmark`
- **Literature & OEIS proximity**:
  - Low Autocorrelation Binary Sequences (LABS, **OEIS A102780**), Golay merit factor $F$, Rudin–Shapiro ($F=3$), and Borwein–Choi–Jedwab–Katz–Schmidt (`arXiv:1105.5180`, `1205.0260`, `1205.1069`, $F > 6.342$).
- **Why non-saturated & non-memorizable**:
  - Published Barker/Golay/LABS sequences and Jacobi-symbol constructions optimize the unweighted ($w_k \equiv 1$) binary objective.
  - `F08` weights each autocorrelation lag $C_k^2$ by a seed-generated $w_k \in \{1,\dots,4\}$ and alternates between pure Littlewood ($\{-1,1\}$) and dense ternary ($\{-1,0,1\}$, $\operatorname{nnz} \ge \lceil 0.8n \rceil$), invalidating lookup tables of OEIS A102780 sequences.

### F09 — `F09_constrained_debruijn_cover`
- **Exact `search_web` query**: `constrained De Bruijn sequence forbidden factors weighted k-mer covering longest walk arXiv OEIS`
- **Literature & OEIS proximity**:
  - Cut-down / weight-constrained De Bruijn sequences (Ruskey–Sawada–Williams; `arXiv:2005.03102`, `arXiv:2607.22350`), RLL-constrained De Bruijn graphs, and spectrum-preserving string sets (eulertigs/matchtigs); **OEIS A149509**.
- **Why non-saturated & non-memorizable**:
  - Standard De Bruijn constructions assume an Eulerian full digraph.
  - `F09` prunes seed-chosen length-3 forbidden factors $\mathcal{F}$ (breaking Eulerianity) and maximizes the sum of seed-generated weights $W(u) \in \{1,\dots,15\}$ over distinct $k$-mers in a length-$\le L$ walk — an instance-specific Prize-Collecting Longest Walk problem.

### F10 — `F10_frac_chromatic_dual_cert`
- **Exact `search_web` query**: `fractional chromatic number exact rational LP certificate weighted independent sets NP-hard arXiv benchmark`
- **Literature & OEIS proximity**:
  - Fractional chromatic number $\chi_f(G)$ (Grötschel–Lovász–Schrijver; exact decision-diagram & column-generation benchmarks on **DIMACS** graph coloring instances).
- **Why non-saturated & non-memorizable**:
  - DIMACS graphs are fixed public graphs with widely published bounds.
  - `F10` generates fresh seed-parameterized graphs (planted $C_5$ + 40% random edges) with seed-generated vertex weights $w(v) \in \{1,\dots,5\}$ and requires a self-certifying exact rational independent-set cover verified with zero floating-point tolerance.
