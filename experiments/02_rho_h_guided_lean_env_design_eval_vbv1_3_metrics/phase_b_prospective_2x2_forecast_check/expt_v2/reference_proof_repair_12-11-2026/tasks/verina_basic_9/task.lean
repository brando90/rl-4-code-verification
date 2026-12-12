-- !benchmark @start import type=solution

-- !benchmark @end import

-- !benchmark @start solution_aux

-- !benchmark @end solution_aux

-- !benchmark @start precond_aux

-- !benchmark @end precond_aux

@[reducible, simp]
def hasCommonElement_precond (a : Array Int) (b : Array Int) : Prop :=
  -- !benchmark @start precond
  a.size > 0 ∧ b.size > 0
  -- !benchmark @end precond


-- !benchmark @start code_aux

-- !benchmark @end code_aux


def hasCommonElement (a : Array Int) (b : Array Int) (h_precond : hasCommonElement_precond (a) (b)) : Bool :=
  -- !benchmark @start code
  a.any fun x => b.any fun y => x = y
  -- !benchmark @end code


-- !benchmark @start postcond_aux

-- !benchmark @end postcond_aux


@[reducible, simp]
def hasCommonElement_postcond (a : Array Int) (b : Array Int) (result: Bool) (h_precond : hasCommonElement_precond (a) (b)) :=
  -- !benchmark @start postcond
  (∃ i j, i < a.size ∧ j < b.size ∧ a[i]! = b[j]!) ↔ result
  -- !benchmark @end postcond


-- !benchmark @start proof_aux

theorem hasCommonElement_indices (a b : Array Int) :
    (∃ i j, i < a.size ∧ j < b.size ∧ a[i]! = b[j]!) ↔
      (a.any fun x => b.any fun y => x = y) = true := by
  constructor
  · rintro ⟨i, j, hi, hj, heq⟩
    simp only [Array.any_eq, decide_eq_true_eq]
    refine ⟨i, hi, j, hj, ?_⟩
    simpa only [getElem!_pos a i hi, getElem!_pos b j hj] using heq
  · intro h
    simp only [Array.any_eq, decide_eq_true_eq] at h
    rcases h with ⟨i, hi, j, hj, heq⟩
    refine ⟨i, j, hi, hj, ?_⟩
    simpa only [getElem!_pos a i hi, getElem!_pos b j hj] using heq

@[simp ↓] theorem hasCommonElement_postcond_membership (a b : Array Int)
    (r : Bool) (h : hasCommonElement_precond a b) :
    hasCommonElement_postcond a b r h ↔
      ((∃ x ∈ a, ∃ y ∈ b, x = y) ↔ r = true) := by
  unfold hasCommonElement_postcond
  rw [hasCommonElement_indices]
  simp only [Array.any_eq_true', decide_eq_true_eq]

-- !benchmark @end proof_aux


theorem hasCommonElement_spec_satisfied (a: Array Int) (b: Array Int) (h_precond : hasCommonElement_precond (a) (b)) :
    hasCommonElement_postcond (a) (b) (hasCommonElement (a) (b) h_precond) h_precond := by
  -- !benchmark @start proof
  exact hasCommonElement_indices a b
  -- !benchmark @end proof
