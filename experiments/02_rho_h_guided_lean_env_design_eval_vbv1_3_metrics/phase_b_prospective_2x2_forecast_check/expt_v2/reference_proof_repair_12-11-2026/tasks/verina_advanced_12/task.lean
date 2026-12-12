-- !benchmark @start import type=solution

-- !benchmark @end import

-- !benchmark @start solution_aux

-- !benchmark @end solution_aux

-- !benchmark @start precond_aux

-- !benchmark @end precond_aux
@[reducible]
def firstDuplicate_precond (lst : List Int) : Prop :=
  -- !benchmark @start precond
  True
  -- !benchmark @end precond


-- !benchmark @start code_aux

-- !benchmark @end code_aux


def firstDuplicate (lst : List Int) (h_precond : firstDuplicate_precond (lst)) : Option Int :=
  -- !benchmark @start code
  let rec helper (seen : List Int) (rem : List Int) : Option Int :=
    match rem with
    | [] => none
    | h :: t => if seen.contains h then some h else helper (h :: seen) t
  helper [] lst
  -- !benchmark @end code


-- !benchmark @start postcond_aux
def secondOccIdx (lst : List Int) (v : Int) : Nat :=
  let first := lst.idxOf v
  first + 1 + (lst.drop (first + 1)).idxOf v
-- !benchmark @end postcond_aux


@[reducible]
def firstDuplicate_postcond (lst : List Int) (result: Option Int) (h_precond : firstDuplicate_precond (lst)) : Prop :=
  -- !benchmark @start postcond
  match result with
  | none => List.Nodup lst
  | some x =>
      lst.count x > 1 ∧
      lst.all (fun y => (lst.count y = 1) ∨ (secondOccIdx lst x ≤ secondOccIdx lst y))
  -- !benchmark @end postcond


-- !benchmark @start proof_aux

private theorem secondOccIdx_cons_ne (a y : Int) (t : List Int) (h : a ≠ y) :
    secondOccIdx (a :: t) y = secondOccIdx t y + 1 := by
  simp only [secondOccIdx, List.idxOf_cons, cond_eq_if, beq_iff_eq, h, ↓reduceIte]
  simp only [List.drop_succ_cons]
  omega

private theorem secondOccIdx_prefix (p s : List Int) (y : Int) (hp : p.Nodup) :
    secondOccIdx (p ++ s) y =
      p.length + (if y ∈ p then s.idxOf y else secondOccIdx s y) := by
  induction p with
  | nil => simp
  | cons a p ih =>
    obtain ⟨ha, hp⟩ := List.nodup_cons.mp hp
    by_cases h : a = y
    · subst a
      simp [secondOccIdx, List.idxOf_append, ha, Nat.add_assoc,
        Nat.add_comm]
    · rw [List.cons_append, secondOccIdx_cons_ne a y (p ++ s) h, ih hp]
      simp [List.mem_cons, Ne.symm h, Nat.add_assoc, Nat.add_comm, Nat.add_left_comm]

private theorem firstDuplicate_helper_shape (seen rem : List Int) (hs : seen.Nodup) :
    match firstDuplicate.helper seen rem with
    | none => (seen.reverse ++ rem).Nodup
    | some x => ∃ p t, (seen.reverse ++ rem) = p ++ x :: t ∧ p.Nodup ∧ x ∈ p := by
  induction rem generalizing seen with
  | nil =>
    simpa [firstDuplicate.helper] using (List.reverse_perm seen).nodup_iff.mpr hs
  | cons a t ih =>
    by_cases h : a ∈ seen
    · simp only [firstDuplicate.helper, List.contains_iff_mem.mpr h, ↓reduceIte]
      exact ⟨seen.reverse, t, rfl, (List.reverse_perm seen).nodup_iff.mpr hs, List.mem_reverse.mpr h⟩
    · have hn : (a :: seen).Nodup := List.nodup_cons.mpr ⟨h, hs⟩
      have hi := ih (a :: seen) hn
      simpa [firstDuplicate.helper, List.contains_iff_mem, h,
        List.reverse_cons, List.append_assoc] using hi

-- !benchmark @end proof_aux


theorem firstDuplicate_spec_satisfied (lst: List Int) (h_precond : firstDuplicate_precond (lst)) :
    firstDuplicate_postcond (lst) (firstDuplicate (lst) h_precond) h_precond := by
  -- !benchmark @start proof
  have hshape := firstDuplicate_helper_shape [] lst (by simp)
  unfold firstDuplicate firstDuplicate_postcond
  cases he : firstDuplicate.helper [] lst with
  | none =>
    simpa [he] using hshape
  | some x =>
    simp only [he, List.reverse_nil, List.nil_append] at hshape
    obtain ⟨p, t, rfl, hp, hx⟩ := hshape
    constructor
    · have hc := hp.count (a := x)
      simp only [hx, ↓reduceIte] at hc
      simp only [List.count_append, List.count_cons_self, hc]
      omega
    · apply List.all_eq_true.mpr
      intro y hy
      apply decide_eq_true
      right
      rw [secondOccIdx_prefix p (x :: t) x hp,
        secondOccIdx_prefix p (x :: t) y hp]
      simp only [hx, ↓reduceIte, List.idxOf_cons_self, Nat.add_zero]
      exact Nat.le_add_right _ _
  -- !benchmark @end proof
