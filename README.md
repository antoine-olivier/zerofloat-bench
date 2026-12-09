# ZeroFloat-Bench

Most math benchmarks for AI run out of room quickly or leak into training data. **ZeroFloat-Bench** generates fresh constructive math puzzles from any seed and checks every answer using exact integer or rational arithmetic, with zero floating-point rounding. Every problem family ships two independent Python verifiers with zero external dependencies.

**Technical scope:** A suite of **10 seed-parameterized, non-saturable constructive mathematical problem families** with **100% exact mechanical verification** (pure Python stdlib, `int` / `fractions.Fraction`, zero floating-point arithmetic).

## Why ZeroFloat-Bench?

Static single-answer math benchmarks saturate quickly and suffer from training-set contamination. ZeroFloat-Bench follows four frontier-eval design principles:

1. **Explicit constructive submissions**: Candidates output a concrete mathematical object (integer set, edge-colored graph, Lee-metric code, integer sequence, sparse ternary matrix, integer grid packing, permutation, ternary polynomial, constrained word, or rational independent-set cover).
2. **Exact, zero-float dual verification**: Every family ships **two algorithmically independent verifiers** (`verifier_a.py` and `verifier_b.py`) in 100% Python stdlib (`int` / `Fraction`), audited via AST for zero floats and fail-closed on every type/schema anomaly (`bool`-as-`int`, `NaN`, duplicates, extra keys, cap overflow).
3. **Continuous, non-saturable scores**: Exact `int` or reduced `Fraction` objectives (`maximize` or `minimize`) with no trivial closed-form optimum at scale.
4. **Anti-contamination by construction**: Deterministic SHA-256 counter-mode instance generation `generate(seed, size)` (`common/prng.py`) + **50 sealed private evaluation seeds** committed via SHA-256 in [`private_seeds_commitment.json`](private_seeds_commitment.json).

## The 10 Families

| ID | Mathematical Structure | Score | Direction |
|---|---|---|---|
| `F01_weighted_sidon_avoid` | Weighted 3-term & Sidon equation-free integer sets | `int` | maximize |
| `F02_ramsey_edge_coloring` | Weighted asymmetric Ramsey-Turán partial 2-coloring ($K_3, C_4, K_4$) | `int` | maximize |
| `F03_lee_parity_code` | Block-parity constrained Lee-distance codes over $\mathbb{Z}_q^L$ | `int` | maximize |
| `F04_autocorr_diff_base` | Weighted discrete autoconvolution inequality ratio | `Fraction` | minimize |
| `F05_sparse_ternary_det` | Sparse zero-masked ternary matrices maximizing $|\det(A)|$ | `int` | maximize |
| `F06_grid_no_collinear_isosceles` | Weighted integer grid packing avoiding collinear & isosceles triples | `int` | maximize |
| `F07_pattern_avoid_perm_stat` | Pattern-avoiding permutations maximizing weighted assignment + peaks | `int` | maximize |
| `F08_littlewood_l4_merit` | Generalized Littlewood/ternary polynomials minimizing $L_4$ sidelobe ratio | `Fraction` | minimize |
| `F09_constrained_debruijn_cover` | Forbidden-factor constrained word maximizing distinct weighted $k$-mers | `int` | maximize |
| `F10_frac_chromatic_dual_cert` | Weighted fractional chromatic number with exact rational cover certificate | `Fraction` | minimize |

Each family directory `families/FXX_<slug>/` contains `SPEC.md`, `generator.py`, `verifier_a.py`, `verifier_b.py`, `baseline_naive.py`, `brute_force_small.py`, and `adversarial_fakes.py`.

## Quickstart (Zero External Dependencies)

Requires Python 3.11+ (tested on Python 3.13.17, 100% stdlib for verifiers and harness):

```bash
# Run full verification suite (AST audit, 40 fakes, 5000 differential fuzz tests,
# 13,345 brute-force states, harness receipt, commitment check)
python reproduce.py

# Run Pass 1 hostile reward-hacking & DoS red-team suite (190 attacks + DoS probes)
python pass1_reward_hacking.py

# Evaluate a candidate submission bundle and emit a canonical SHA-256 receipt
python harness_eval.py --input candidate_bundle.json --output receipt.json
python harness_eval.py --verify-receipt receipt.json

# Run the multi-solver leaderboard benchmark (baseline vs strong metaheuristics)
python benchmark_solvers.py
```

## Audits & Integrity

- **Pass 1 (Reward Hacking & DoS)**: [`docs/PASS1-REWARD-HACKING.md`](docs/PASS1-REWARD-HACKING.md)
- **Pass 3 (Literature & Non-Contamination)**: [`docs/CONTAMINATION-AUDIT.md`](docs/CONTAMINATION-AUDIT.md)
- **Private Seeds Commitment**: [`private_seeds_commitment.json`](private_seeds_commitment.json) (50 SHA-256 commitments; plaintext seeds are stored strictly offline outside this repository).

## License

MIT License (see [`LICENSE`](LICENSE)).
