-- !benchmark @start import type=solution

-- !benchmark @end import

-- !benchmark @start solution_aux

-- !benchmark @end solution_aux

-- !benchmark @start precond_aux

-- !benchmark @end precond_aux
@[reducible]
def isPowerOfTwo_precond (n : Int) : Prop :=
  -- !benchmark @start precond
  True
  -- !benchmark @end precond


-- !benchmark @start code_aux

-- !benchmark @end code_aux


def isPowerOfTwo (n : Int) (h_precond : isPowerOfTwo_precond (n)) : Bool :=
  -- !benchmark @start code
  if n <= 0 then false
  else
    let rec aux (m : Int) (fuel : Nat) : Bool :=
      if fuel = 0 then false
      else if m = 1 then true
      else if m % 2 ≠ 0 then false
      else aux (m / 2) (fuel - 1)
    aux n n.natAbs
  -- !benchmark @end code


-- !benchmark @start postcond_aux
def pow (base : Int) (exp : Nat) : Int :=
  match exp with
  | 0 => 1
  | n+1 => base * pow base n
-- !benchmark @end postcond_aux


@[reducible]
def isPowerOfTwo_postcond (n : Int) (result: Bool) (h_precond : isPowerOfTwo_precond (n)) : Prop :=
  -- !benchmark @start postcond
  if result then ∃ (x : Nat), (pow 2 x = n) ∧ (n > 0)
  else ¬ (∃ (x : Nat), (pow 2 x = n) ∧ (n > 0))
  -- !benchmark @end postcond


-- !benchmark @start proof_aux

theorem pow_two_pos (k : Nat) : 0 < pow 2 k := by
  induction k with
  | zero => simp [pow]
  | succ k ih => simp only [pow]; omega

theorem power_two_step (m : Int) (hm : 0 < m) (hne : m ≠ 1) :
    (∃ k, pow 2 k = m ∧ 0 < m) ↔
      m % 2 = 0 ∧ (∃ k, pow 2 k = m / 2 ∧ 0 < m / 2) := by
  constructor
  · rintro ⟨k, hk, _⟩
    cases k with
    | zero => simp only [pow] at hk; omega
    | succ k =>
      simp only [pow] at hk
      have hp := pow_two_pos k
      constructor
      · omega
      · exact ⟨k, by omega, by omega⟩
  · rintro ⟨he, k, hk, hp⟩
    exact ⟨k + 1, by simp only [pow]; omega, hm⟩

theorem power_two_aux_correct (fuel : Nat) (m : Int)
    (hm : 0 < m) (hf : m ≤ (fuel : Int)) :
    isPowerOfTwo.aux m fuel = true ↔ ∃ k, pow 2 k = m ∧ 0 < m := by
  induction fuel generalizing m with
  | zero => omega
  | succ fuel ih =>
    rw [isPowerOfTwo.aux]
    simp only [Nat.succ_ne_zero, ↓reduceIte]
    by_cases h1 : m = 1
    · subst m
      simp only [↓reduceIte]
      exact ⟨fun _ => ⟨0, rfl, by omega⟩, fun _ => True.intro⟩
    · have hs := power_two_step m hm h1
      by_cases he : m % 2 = 0
      · have hp : 0 < m / 2 := by omega
        have hb : m / 2 ≤ (fuel : Int) := by omega
        simp only [he, true_and] at hs
        simpa only [h1, he, not_true_eq_false, ↓reduceIte,
          Nat.add_sub_cancel] using (ih (m / 2) hp hb).trans hs.symm
      · rw [if_neg h1, if_pos he]
        simp only [Bool.false_eq_true, hs, he, false_and]

-- !benchmark @end proof_aux


theorem isPowerOfTwo_spec_satisfied (n: Int) (h_precond : isPowerOfTwo_precond (n)) :
    isPowerOfTwo_postcond (n) (isPowerOfTwo (n) h_precond) h_precond := by
  -- !benchmark @start proof
  unfold isPowerOfTwo_postcond isPowerOfTwo
  by_cases hn : n ≤ 0
  · simp only [hn, ↓reduceIte, Bool.false_eq_true]
    rintro ⟨k, hk, hp⟩
    omega
  · have hp : 0 < n := by omega
    have hb : n ≤ (n.natAbs : Int) := Int.le_natAbs
    have hc := power_two_aux_correct n.natAbs n hp hb
    simp only [hn, ↓reduceIte]
    cases he : isPowerOfTwo.aux n n.natAbs with
    | false =>
      simp only [Bool.false_eq_true, ↓reduceIte]
      intro h
      have := hc.mpr h
      simp [he] at this
    | true =>
      simp only [↓reduceIte]
      exact hc.mp he
  -- !benchmark @end proof


