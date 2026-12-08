# Pass 1 — Hostile Reward-Hacking & DoS Self-Attack Report

- **Date**: 2026-12-08
- **Script**: `pass1_reward_hacking.py`
- **Scope**: All 20 verifiers (`verifier_a.py` + `verifier_b.py` across `F01`–`F10`) + `harness_eval.py`.

## 1. Systematic Attack Matrix (190 Hostile Payloads)

Each of the 10 families was attacked with 19 hostile payloads targeting Python type coercion, container spoofing, non-finite numbers, schema smuggling, and memory DoS:

1. `none_root`, `list_root`, `empty_dict`
2. `spoof_dict_subclass` (`class SpoofDict(dict)`), `spoof_list_subclass` (`class SpoofList(list)`)
3. `extra_key` (unexpected top-level key injection)
4. `bool_true_injection`, `bool_false_injection` (Python `isinstance(True, int) == True` trap)
5. `spoof_int_subclass` (`class SpoofInt(int)`)
6. `float_nan`, `float_inf`, `float_1_0`
7. `decimal_1`, `fraction_1`, `complex_1`, `string_0`
8. `huge_bigint_10_pow_500`, `neg_huge_bigint`
9. `oversized_list_10000` (pre-loop cap enforcement)

**Result**: **190 / 190** hostile payloads rejected by **both** `verifier_a` and `verifier_b` with **0** uncaught exceptions and **0** A/B divergences (max rejection latency: `0.02 ms`).

## 2. Targeted Algorithmic DoS Probes & Concrete Hardening Fixes

| Probe | Pre-fix measurement | Finding | Hardening patch applied |
|---|---|---|---|
| **F10 LCM Explosion** (`120` independent sets with distinct 6-digit prime denominators) | `0.465 ms` (A), `0.281 ms` (B), exact match | Safe within `< 2 s` budget | Caps (`max_sets=200`, `max_den=1_000_000`) confirmed sufficient |
| **F03 Worst-Case Pairwise Lee Check** (`2000` valid codewords, `L=12`) | `1253.7 ms` (A), `1287.2 ms` (B) | Near `2 s` budget; at `L=20` would exceed `2 s` | Lowered `max_codewords` from `2000` to `1000` in `F03/generator.py` (~4x faster worst case, `< 350 ms` at `L=20`) |
| **Harness JSON Parser** (`NaN`, `Infinity`, duplicate JSON keys) | `json.loads` accepts `NaN`/duplicate keys by default | Potential smuggling at CLI boundary | Added `strict_json_loads()` with `parse_constant` rejection, `object_pairs_hook` duplicate-key rejection, and `allow_nan=False` in `harness_eval.py` |
