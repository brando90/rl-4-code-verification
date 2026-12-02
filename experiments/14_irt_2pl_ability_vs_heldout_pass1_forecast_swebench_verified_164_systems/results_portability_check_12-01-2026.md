# Experiment 14 portability check: H2 stop-rule replay with `numpy==2.2.6` and `scipy==1.16.3` — 12-01-2026 (1 Dec 2026)

**Doc link:** https://github.com/brando90/rl-4-code-verification/blob/main/experiments/14_irt_2pl_ability_vs_heldout_pass1_forecast_swebench_verified_164_systems/results_portability_check_12-01-2026.md

**As of:** 12-01-2026 (1 Dec 2026). **Harness and model:** Antigravity CLI (`agy`), Gemini 4 Carbon (high effort), running deterministic CPU code in a fresh `uv 0.12.9` virtual environment on `skampere2.stanford.edu` (CPython `3.12.3`, `CUDA_VISIBLE_DEVICES=''`), zero model calls, no differential testing (no DT).

**TLDR:** **No under default AVX-512 SIMD on `skampere2`; yes (bitwise-exact across all four split sizes) when `NPY_DISABLE_CPU_FEATURES="AVX512F"` is also set.** Installing `numpy==2.2.6` and `scipy==1.16.3` (`expt_v1/requirements-locked-rerun-11-27-2026.txt`) plus editable `rl4cv==0.1.0` (`--no-deps`) in a clean `uv venv` on `skampere2.stanford.edu` (Intel Xeon Platinum 8480+, AVX-512) gives `delta_median = -0.012140169227477793` (`-0.012140`) at `n_A = 50` instead of the published `-0.012138953190928725` (`-0.012139`), an absolute difference of `1.2160365490676561e-06` with exact `positive_splits = 92/2,000` and bitwise-exact matches at `n_A = 25, 100, 250`. Disabling AVX-512 (`NPY_DISABLE_CPU_FEATURES="AVX512F"`, matching the AVX2 SIMD width of `skampere1` where the 10-12-2026 locked run executed) reproduces `-0.012138953190928725` (`-0.012139`) and the entire Experiment 07 H2 block **bitwise-exactly (`abs_diff = 0.0`)**.

---

## 1. Setup and pinned environment

- **Experiment checked:** `experiments/14_irt_2pl_ability_vs_heldout_pass1_forecast_swebench_verified_164_systems`, replaying `experiments/07_scs4c_vs_pass1_swebench_across_models` H2 task splits via `expt_v1/analyze_e14.py` (`load_real`, `verify_forecast`, `replay_e07_splits`, `reproduce_e07_h2`) and `expt_v1/stop_rule_amendment_11-27-2026.py`.
- **Host:** `skampere2.stanford.edu`, Linux `6.8.0-117-generic` `x86_64` (`glibc 2.39`), CPU `Intel(R) Xeon(R) Platinum 8480+` (SIMD extensions detected by NumPy: `SSE..AVX2`, `AVX512F`, `AVX512CD`, `AVX512_SKX`, `AVX512_CLX`, `AVX512_CNL`, `AVX512_ICL`).
- **Virtual environment (`uv 0.12.9`, CPython `3.12.3`):**
  - `numpy==2.2.6` (pinned in `expt_v1/requirements-locked-rerun-11-27-2026.txt`)
  - `scipy==1.16.3` (pinned in `expt_v1/requirements-locked-rerun-11-27-2026.txt`)
  - `rl4cv==0.1.0` (editable install from repository root at commit `a27c62cd92a4c02f42d08ca49d5da34665589cda`, `--no-deps`)
- **Input verification (all passed before replay):**
  - `per_cell_e07.jsonl.gz` SHA-256 `f064c3951860cf4d88879e7c3b81ec42c8b42780923c61198c71f98dc6463a4d` (164 systems × 424 tasks = 69,536 measured entries, 1 inconsistent entry).
  - `analysis_e07.json` SHA-256 `16d551328ab9aedaad399f50fd4d59cf12759e0b377c8040d063dd5ef2c5b3f5`.
  - `expt_v1/forecasts/e14_forecast.json` forecast freeze hash `33de7cd2268f60ed4d4d828d6eec7f5c5b79a9ce457cc8da881f5d54dc706890` (recorded at freeze in commit `9c421666`; the file's own SHA-256 is `3a5c4c18…2d24d2d`, unchanged since that commit) (`verify_forecast == True`).
  - Locked `PROTOCOL.md`, `expt_v1/analyze_e14.py`, `results.md`, and `expt_v1/results/` were not modified.

---

## 2. Results table (deterministic CPU replay, no DT)

Ranked Probability Score (RPS), cross-entropy (CE), and total variation distance (TVD) are `n/a` here because the stop rule compares deterministic Spearman rank-correlation medians and positive-split counts on saved SWE-bench Verified execution receipts (`experiments/07_scs4c_vs_pass1_swebench_across_models`).

| Condition (`skampere2`, CPython 3.12.3, `numpy==2.2.6`, `scipy==1.16.3`) | RPS / CE / TVD | `n_A` | Replayed `delta_median` (full float64) | 6-decimal | Published `delta_median` | `|diff|` | `positive_splits` (replayed / published) | Exact `==` (`analyze_e14.py`) | `stop_rule_amendment_11-27-2026.py` (`atol=5e-6`) |
|---|---|---:|---:|---:|---:|---:|---|---|---|
| Default SIMD (`AVX512F` active) | n/a | 25 | `-0.009360066473104778` | `-0.009360` | `-0.009360066473104778` | `0.0` | `391 / 391` (`2,000` splits) | PASS | PASS |
| **Default SIMD (`AVX512F` active)** | **n/a** | **50** | **`-0.012140169227477793`** | **`-0.012140`** | **`-0.012138953190928725`** | **`1.216e-06`** | **`92 / 92` (`2,000` splits)** | **FAIL** | **FAIL (`mode="exact"` because `numpy=="2.2.6"`)** |
| Default SIMD (`AVX512F` active) | n/a | 100 | `-0.012941050463773973` | `-0.012941` | `-0.012941050463773973` | `0.0` | `7 / 7` (`2,000` splits) | PASS | PASS |
| Default SIMD (`AVX512F` active) | n/a | 250 | `-0.012669847666142708` | `-0.012670` | `-0.012669847666142708` | `0.0` | `0 / 0` (`2,000` splits) | PASS | PASS |
| **`NPY_DISABLE_CPU_FEATURES="AVX512F"` (AVX2 reduction)** | **n/a** | **25** | `-0.009360066473104778` | `-0.009360` | `-0.009360066473104778` | **`0.0`** | `391 / 391` (`2,000` splits) | **PASS** | **PASS** |
| **`NPY_DISABLE_CPU_FEATURES="AVX512F"` (AVX2 reduction)** | **n/a** | **50** | **`-0.012138953190928725`** | **`-0.012139`** | **`-0.012138953190928725`** | **`0.0`** | **`92 / 92` (`2,000` splits)** | **PASS** | **PASS** |
| **`NPY_DISABLE_CPU_FEATURES="AVX512F"` (AVX2 reduction)** | **n/a** | **100** | `-0.012941050463773973` | `-0.012941` | `-0.012941050463773973` | **`0.0`** | `7 / 7` (`2,000` splits) | **PASS** | **PASS** |
| **`NPY_DISABLE_CPU_FEATURES="AVX512F"` (AVX2 reduction)** | **n/a** | **250** | `-0.012669847666142708` | `-0.012670` | `-0.012669847666142708` | **`0.0`** | `0 / 0` (`2,000` splits) | **PASS** | **PASS** |

With `NPY_DISABLE_CPU_FEATURES="AVX512F"`, both stop-rule booleans in `reproduce_e07_h2` (`e07_code_on_replayed_stream_equals_published_h2` and `replayed_permutations_reproduce_published_medians_and_counts`) evaluate to `True`.

---

## 3. Diagnosis and consequence for reruns

1. **Why `numpy==2.2.6` alone still gives `-0.012140` on `skampere2`:** Both Experiment 07 (`10-07-2026`) and Experiment 14's locked run (`10-12-2026`) ran on `skampere1` (AMD EPYC, AVX2 256-bit SIMD, no AVX-512). `skampere2` is an Intel Xeon Platinum 8480+ with `AVX512F` 512-bit SIMD. In `analyze_e07.system_scores`, the 50-task float64 mean (`np.mean`) accumulates in 8-wide SIMD lanes under `AVX512F` versus 4-wide lanes under `AVX2`, changing one near-tied pair of system scores by 1 ULP (`~1.1e-16`). Unlike `analyze_e14.py`'s IRT forecast ranking (which rounds to 12 decimals before ranking), `reproduce_e07_h2` calls `rl4cv.scs4c.spearman` on unrounded `scs_a`, shifting one split near the median (`sorted_deltas[999..1000] = [-0.01214186146190177, -0.012138476993053815]`, midpoint `-0.012140169227477793`).
2. **Consequence for [AMENDMENT_stop_rule_numpy_pin_11-27-2026.md](AMENDMENT_stop_rule_numpy_pin_11-27-2026.md):**
   - For an exact rerun of `expt_v1/analyze_e14.py` on an AVX-512 host (`skampere2` or `skampere3`), install `numpy==2.2.6` and `scipy==1.16.3` **and** export `NPY_DISABLE_CPU_FEATURES="AVX512F"` alongside `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1`.
   - Note that `expt_v1/stop_rule_amendment_11-27-2026.py` selects `mode = "exact"` whenever `numpy_version == "2.2.6"`, so without `NPY_DISABLE_CPU_FEATURES="AVX512F"` it also returns `ok: False` on `skampere2` even though the `1.216e-06` SIMD drift is well inside its `5e-6` tolerance.

---

## 4. Reproduction command

```bash
uv venv --python /usr/bin/python3 .venv_e14
uv pip install --python .venv_e14/bin/python -r experiments/14_irt_2pl_ability_vs_heldout_pass1_forecast_swebench_verified_164_systems/expt_v1/requirements-locked-rerun-11-27-2026.txt
uv pip install --no-deps --python .venv_e14/bin/python -e .
# Default AVX-512 on skampere2 -> -0.012140169227477793 (exact == False); with NPY_DISABLE_CPU_FEATURES=AVX512F -> -0.012138953190928725 (exact == True)
NPY_DISABLE_CPU_FEATURES="AVX512F" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  .venv_e14/bin/python -c 'import sys; sys.path.insert(0, "experiments/14_irt_2pl_ability_vs_heldout_pass1_forecast_swebench_verified_164_systems/expt_v1"); import analyze_e14 as a; d, e = a.load_real(); p = a.replay_e07_splits(d.n_tasks, d.n_sys); print(a.reproduce_e07_h2(d, e["H2_held_out_prediction"], p))'
```

**TLDR-end:** [rl4cv: exp 14 portability check 12-01-2026] In a fresh `uv venv` with `numpy==2.2.6` and `scipy==1.16.3` on `skampere2` (Intel Xeon AVX-512), the default replay at `n_A = 50` gives `-0.012140169227477793` (`92/2,000` positive splits, `|diff| = 1.22e-6`, not bitwise-equal to `-0.012138953190928725`), whereas adding `NPY_DISABLE_CPU_FEATURES="AVX512F"` reproduces `-0.012138953190928725` (`-0.012139`) and all four H2 sizes bitwise-exactly.
