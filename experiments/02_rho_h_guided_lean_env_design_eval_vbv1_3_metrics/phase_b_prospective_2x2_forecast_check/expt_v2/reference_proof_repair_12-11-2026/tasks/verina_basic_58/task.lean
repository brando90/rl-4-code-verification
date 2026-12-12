-- !benchmark @start import type=solution

-- !benchmark @end import

-- !benchmark @start solution_aux

-- !benchmark @end solution_aux

-- !benchmark @start precond_aux

-- !benchmark @end precond_aux
@[reducible, simp]
def double_array_elements_precond (s : Array Int) : Prop :=
  -- !benchmark @start precond
  True
  -- !benchmark @end precond


-- !benchmark @start code_aux
def double_array_elements_aux (s_old s : Array Int) (i : Nat) : Array Int :=
  if i < s.size then
    let new_s := s.set! i (2 * (s_old[i]!))
    double_array_elements_aux s_old new_s (i + 1)
  else
    s
-- !benchmark @end code_aux


def double_array_elements (s : Array Int) (h_precond : double_array_elements_precond (s)) : Array Int :=
  -- !benchmark @start code
  double_array_elements_aux s s 0
  -- !benchmark @end code


-- !benchmark @start postcond_aux

-- !benchmark @end postcond_aux


@[reducible, simp]
def double_array_elements_postcond (s : Array Int) (result: Array Int) (h_precond : double_array_elements_precond (s)) :=
  -- !benchmark @start postcond
  result.size = s.size ∧ ∀ i, i < s.size → result[i]! = 2 * s[i]!
  -- !benchmark @end postcond


-- !benchmark @start proof_aux
theorem double_array_elements_aux_spec (s_old : Array Int) :
    ∀ (n : Nat) (s : Array Int) (i : Nat), s.size - i = n → s.size = s_old.size →
    (∀ j, j < i → j < s.size → s[j]! = 2 * s_old[j]!) →
    (double_array_elements_aux s_old s i).size = s.size ∧
    ∀ j, j < s.size → (double_array_elements_aux s_old s i)[j]! = 2 * s_old[j]! := by
  intro n
  induction n with
  | zero =>
    intro s i hn hsz hpre
    have hi : ¬ i < s.size := by omega
    rw [double_array_elements_aux, if_neg hi]
    exact ⟨rfl, fun j hj => hpre j (by omega) hj⟩
  | succ k ih =>
    intro s i hn hsz hpre
    have hi : i < s.size := by omega
    rw [double_array_elements_aux, if_pos hi]
    have hsz' : (s.set! i (2 * s_old[i]!)).size = s.size := by simp
    have h := ih (s.set! i (2 * s_old[i]!)) (i + 1) (by omega) (by omega) (by
      intro j hj hjs
      rw [hsz'] at hjs
      by_cases hji : j = i
      · subst hji
        simp [Array.set!, Array.setIfInBounds, hjs]
      · have hne : i ≠ j := fun h => hji h.symm
        have hj' : j < i := by omega
        have := hpre j hj' hjs
        have hjs2 : j < (s.set! i (2 * s_old[i]!)).size := by rw [hsz']; exact hjs
        rw [getElem!_pos (s.set! i (2 * s_old[i]!)) j hjs2]
        rw [getElem!_pos s j hjs] at this
        rw [← this]
        simp only [Array.set!]
        exact Array.getElem_setIfInBounds_ne (by simpa using hjs) hne)
    rw [hsz'] at h
    exact h

-- bounded-quantifier unfolding so `simp` can evaluate the postcondition on concrete arrays
attribute [local simp] Nat.forall_lt_succ_right Nat.exists_lt_succ_right

-- !benchmark @end proof_aux


theorem double_array_elements_spec_satisfied (s: Array Int) (h_precond : double_array_elements_precond (s)) :
    double_array_elements_postcond (s) (double_array_elements (s) h_precond) h_precond := by
  -- !benchmark @start proof
  have h := double_array_elements_aux_spec s (s.size - 0) s 0 rfl rfl (fun j hj _ => absurd hj (Nat.not_lt_zero j))
  exact h
  -- !benchmark @end proof
