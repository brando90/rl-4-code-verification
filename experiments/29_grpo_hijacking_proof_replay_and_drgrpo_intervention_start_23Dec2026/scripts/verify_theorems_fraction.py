#!/usr/bin/env python3
"""Exact rational (fractions.Fraction) numerical companion check for all 10 Lean 4 theorems
in lean/GRPOHijackingAndUtilityLaws.lean (Exp 29A + Exp 36). Zero floating-point approximation."""
from fractions import Fraction
import json, random
from pathlib import Path


def mean_frac(xs):
    return sum(xs, Fraction(0)) / Fraction(len(xs))


def var_frac(xs):
    m = mean_frac(xs)
    return sum((x - m) ** 2 for x in xs) / Fraction(len(xs))


def grpo_l2_sq(xs):
    v = var_frac(xs)
    assert v > 0
    m = mean_frac(xs)
    return sum((x - m) ** 2 / v for x in xs)


def drgrpo_l2_sq(xs):
    m = mean_frac(xs)
    return sum((x - m) ** 2 for x in xs)


def main():
    rng = random.Random(20261223)
    checks = {
        "thm1_grpo_adv_l2_sq_eq_G": 0,
        "thm2_grpo_hijacking_scale_invariance": 0,
        "thm3_drgrpo_popoviciu_bound": 0,
        "thm3a_strict_gated_all_fail_zero": 0,
        "thm3b_strict_gated_any_strict_identity": 0,
        "thm4a_linear_neg_slope_unbounded": 0,
        "thm4b_4c_michaelis_menten_bounds_and_limit": 0,
        "thm5a_5b_eps_grpo_exact_and_lower_bound": 0,
    }

    # Theorems 1 & 2: 500 non-constant rational vectors of sizes G in {2,4,8,16}
    for _ in range(500):
        G = rng.choice([2, 4, 8, 16])
        xs = [Fraction(rng.randint(0, 50), 100) for _ in range(G)]
        if len(set(xs)) < 2:
            xs[0] += Fraction(1, 100)
        assert grpo_l2_sq(xs) == Fraction(G)
        checks["thm1_grpo_adv_l2_sq_eq_G"] += 1

        # Scale invariance against a genuine binary mixed proof vector
        eps = Fraction(rng.randint(1, 50), 1000)
        ys_scaled = [eps * x for x in xs]
        zs_binary = [Fraction(1)] + [Fraction(0)] * (G - 1)
        assert grpo_l2_sq(ys_scaled) == grpo_l2_sq(zs_binary) == Fraction(G)
        checks["thm2_grpo_hijacking_scale_invariance"] += 1

    # Theorem 3: Popoviciu bound on [0, eps]^G (500 instances + extremal half-0/half-eps witness)
    for _ in range(500):
        G = rng.choice([2, 4, 8, 16])
        eps = Fraction(rng.randint(1, 200), 1000)
        xs = [Fraction(rng.randint(0, 100), 100) * eps for _ in range(G)]
        bound = Fraction(G) * eps * eps / Fraction(4)
        assert drgrpo_l2_sq(xs) <= bound
        checks["thm3_drgrpo_popoviciu_bound"] += 1
    # Exact tightness witness: half 0, half eps
    eps = Fraction(5, 100)
    tight = [Fraction(0)] * 4 + [eps] * 4
    assert drgrpo_l2_sq(tight) == Fraction(8) * eps * eps / Fraction(4)

    # Theorem 3A & 3B: Strict-gated smooth == 0 when all strict == 0, == r_smooth when any strict == 1
    for _ in range(200):
        G = rng.choice([2, 4, 8, 16])
        raw_smooth = [Fraction(rng.randint(0, 100), 100) for _ in range(G)]
        s_fail = [False] * G
        ind_fail = Fraction(1) if any(s_fail) else Fraction(0)
        gated_fail = [ind_fail * s for s in raw_smooth]
        assert drgrpo_l2_sq(gated_fail) == Fraction(0)
        checks["thm3a_strict_gated_all_fail_zero"] += 1
        s_pass = [False] * G
        s_pass[rng.randrange(G)] = True
        ind_pass = Fraction(1) if any(s_pass) else Fraction(0)
        gated_pass = [ind_pass * s for s in raw_smooth]
        assert gated_pass == raw_smooth
        checks["thm3b_strict_gated_any_strict_identity"] += 1

    # Theorem 4A: Linear negative-slope law c0 - b*t exceeds any M
    for _ in range(200):
        c0 = Fraction(rng.randint(-10, 10), 1)
        b = Fraction(rng.randint(1, 10), 10)
        M = Fraction(rng.randint(1, 100), 1)
        # Witness log_rho = (c0 - M - 1) / b gives c0 - b * log_rho = M + 1 > M
        log_rho = (c0 - M - Fraction(1)) / b
        assert c0 - b * log_rho > M
        checks["thm4a_linear_neg_slope_unbounded"] += 1

    # Theorems 4B & 4C: Michaelis-Menten bounds in [0, 1) and starvation limit < delta
    for _ in range(200):
        rho0 = Fraction(rng.randint(1, 50), 10)
        rho = Fraction(rng.randint(0, 5000), 100)
        val = rho / (rho + rho0)
        assert Fraction(0) <= val < Fraction(1)
        delta = Fraction(1, rng.randint(2, 1000))
        rho_small = rho0 * delta / Fraction(2)
        assert rho_small / (rho_small + rho0) < delta
        checks["thm4b_4c_michaelis_menten_bounds_and_limit"] += 1

    # Theorems 5A & 5B: Exact rational check of eps-stabilized GRPO identity and lower bound
    # Construct rational-std vectors (half 0, half 2*sigma => exact mean=sigma, exact std=sigma!)
    for _ in range(300):
        G = rng.choice([2, 4, 8, 16])
        sigma = Fraction(rng.randint(1, 50), 1000)
        xs = [Fraction(0)] * (G // 2) + [Fraction(2) * sigma] * (G // 2)
        assert var_frac(xs) == sigma * sigma
        c = Fraction(rng.randint(0, 50), 100)
        eps = c * sigma * Fraction(rng.randint(0, 100), 100)  # satisfies 0 <= eps <= c * sigma
        m = mean_frac(xs)
        lhs = sum(((x - m) / (sigma + eps)) ** 2 for x in xs)
        exact_rhs = Fraction(G) * (sigma / (sigma + eps)) ** 2
        lb = Fraction(G) / ((Fraction(1) + c) ** 2)
        assert lhs == exact_rhs and lhs >= lb
        checks["thm5a_5b_eps_grpo_exact_and_lower_bound"] += 1

    out = {
        "status": "PASS",
        "n_theorems_checked": 10,
        "exact_arithmetic": "python fractions.Fraction",
        "seed": 20261223,
        "checks": checks,
        "total_assertions": sum(checks.values()) + 1,
        "example_drgrpo_energy_reduction_at_eps_0p05": {
            "G": 8,
            "eps": "0.05",
            "std_grpo_l2_sq": 8.0,
            "drgrpo_max_l2_sq_popoviciu": float(Fraction(8) * Fraction(5, 100) ** 2 / 4),
            "min_reduction_factor": float(Fraction(4) / Fraction(5, 100) ** 2),
        },
    }
    res_path = Path(__file__).resolve().parents[1] / "results" / "e29a_fraction_check.json"
    res_path.parent.mkdir(parents=True, exist_ok=True)
    res_path.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
