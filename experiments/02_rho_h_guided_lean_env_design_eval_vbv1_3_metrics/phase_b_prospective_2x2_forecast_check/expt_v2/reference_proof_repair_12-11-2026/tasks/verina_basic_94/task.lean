-- !benchmark @start import type=solution

-- !benchmark @end import

-- !benchmark @start solution_aux

-- !benchmark @end solution_aux

-- !benchmark @start precond_aux

-- !benchmark @end precond_aux
@[reducible, simp]
def iter_copy_precond (s : Array Int) : Prop :=
  -- !benchmark @start precond
  True
  -- !benchmark @end precond


-- !benchmark @start code_aux

-- !benchmark @end code_aux


def iter_copy (s : Array Int) (h_precond : iter_copy_precond (s)) : Array Int :=
  -- !benchmark @start code
  let rec loop (i : Nat) (acc : Array Int) : Array Int :=
    if i < s.size then
      match s[i]? with
      | some val => loop (i + 1) (acc.push val)
      | none => acc  -- This case shouldn't happen when i < s.size
    else
      acc
  loop 0 Array.empty
  -- !benchmark @end code


-- !benchmark @start postcond_aux

-- !benchmark @end postcond_aux


@[reducible, simp]
def iter_copy_postcond (s : Array Int) (result: Array Int) (h_precond : iter_copy_precond (s)) :=
  -- !benchmark @start postcond
  (s.size = result.size) ∧ (∀ i : Nat, i < s.size → s[i]! = result[i]!)
  -- !benchmark @end postcond


-- !benchmark @start proof_aux
@[simp] theorem iter_copy_exists_lt_succ_iff (n : Nat) (P : Nat → Prop) :
    (∃ x, x < n + 1 ∧ P x) ↔ (P n ∨ ∃ x, x < n ∧ P x) := by
  constructor
  · rintro ⟨x, hx, hp⟩
    by_cases h : x = n
    · subst h; exact Or.inl hp
    · exact Or.inr ⟨x, by omega, hp⟩
  · rintro (hp | ⟨x, hx, hp⟩)
    · exact ⟨n, by omega, hp⟩
    · exact ⟨x, by omega, hp⟩

theorem iter_copy_loop_toList (s : Array Int) (i : Nat) (acc : Array Int) :
    (iter_copy.loop s i acc).toList = acc.toList ++ s.toList.drop i := by
  induction h : s.size - i generalizing i acc with
  | zero =>
    unfold iter_copy.loop
    have : ¬ i < s.size := by omega
    simp only [this, if_false]
    have : s.toList.length ≤ i := by simp; omega
    simp [List.drop_eq_nil_of_le this]
  | succ n ih =>
    unfold iter_copy.loop
    have hi : i < s.size := by omega
    simp only [hi, if_true, Array.getElem?_eq_getElem hi]
    rw [ih (i+1) (acc.push s[i]) (by omega)]
    have hl : i < s.toList.length := by simp; omega
    rw [List.drop_eq_getElem_cons hl]
    simp

-- !benchmark @end proof_aux


theorem iter_copy_spec_satisfied (s: Array Int) (h_precond : iter_copy_precond (s)) :
    iter_copy_postcond (s) (iter_copy (s) h_precond) h_precond := by
  -- !benchmark @start proof
  have h := iter_copy_loop_toList s 0 Array.empty
  have heq : iter_copy.loop s 0 Array.empty = s := by
    apply Array.ext'
    rw [h]
    simp only [List.drop_zero]
    rfl
  unfold iter_copy_postcond iter_copy
  rw [heq]
  exact ⟨rfl, fun _ _ => rfl⟩
  -- !benchmark @end proof
