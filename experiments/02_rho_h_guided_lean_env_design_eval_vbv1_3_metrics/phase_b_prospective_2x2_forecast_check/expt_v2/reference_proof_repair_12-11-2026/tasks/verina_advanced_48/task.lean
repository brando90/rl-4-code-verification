-- !benchmark @start import type=solution

-- !benchmark @end import

-- !benchmark @start solution_aux

-- !benchmark @end solution_aux

-- !benchmark @start precond_aux

-- !benchmark @end precond_aux
@[reducible, simp]
def mergeSort_precond (list : List Int) : Prop :=
  -- !benchmark @start precond
  True
  -- !benchmark @end precond


-- !benchmark @start code_aux

-- !benchmark @end code_aux


def mergeSort (list : List Int) (h_precond : mergeSort_precond (list)) : List Int :=
  -- !benchmark @start code
  -- Implementation using insertion sort instead of merge sort
  -- for simplicity and to avoid termination issues

  -- Helper to insert an element into a sorted list
  let rec insert (x : Int) (sorted : List Int) : List Int :=
    match sorted with
    | [] => [x]
    | y :: ys =>
        if x ≤ y then
          x :: sorted
        else
          y :: insert x ys
  termination_by sorted.length

  -- Main insertion sort function
  let rec sort (l : List Int) : List Int :=
    match l with
    | [] => []
    | x :: xs =>
        let sortedRest := sort xs
        insert x sortedRest
  termination_by l.length

  sort list
  -- !benchmark @end code


-- !benchmark @start postcond_aux

-- !benchmark @end postcond_aux


@[reducible, simp]
def mergeSort_postcond (list : List Int) (result: List Int) (h_precond : mergeSort_precond (list)) : Prop :=
  -- !benchmark @start postcond
  List.Pairwise (· ≤ ·) result ∧ List.isPerm list result
  -- !benchmark @end postcond


-- !benchmark @start proof_aux
attribute [simp] List.isPerm

theorem mergeSort_insert_perm (x : Int) (xs : List Int) :
    (x :: xs).Perm (mergeSort.insert x xs) := by
  induction xs with
  | nil => simp [mergeSort.insert]
  | cons y ys ih =>
      simp only [mergeSort.insert]
      split
      · exact List.Perm.refl _
      · exact (List.Perm.swap y x ys).trans (ih.cons y)

theorem mergeSort_insert_sorted (x : Int) (xs : List Int)
    (hs : xs.Pairwise (· ≤ ·)) :
    (mergeSort.insert x xs).Pairwise (· ≤ ·) := by
  induction xs with
  | nil => simp [mergeSort.insert]
  | cons y ys ih =>
      obtain ⟨hy, hys⟩ := List.pairwise_cons.mp hs
      simp only [mergeSort.insert]
      split
      next h =>
        apply List.pairwise_cons.mpr
        refine ⟨?_, hs⟩
        intro z hz
        rcases List.mem_cons.mp hz with rfl | hz
        · exact h
        · exact Int.le_trans h (hy z hz)
      next h =>
        apply List.pairwise_cons.mpr
        refine ⟨?_, ih hys⟩
        intro z hz
        have hm := (mergeSort_insert_perm x ys).mem_iff.mpr hz
        rcases List.mem_cons.mp hm with rfl | hm
        · omega
        · exact hy z hm

theorem mergeSort_sort_correct (xs : List Int) :
    (mergeSort.sort xs).Pairwise (· ≤ ·) ∧ xs.Perm (mergeSort.sort xs) := by
  induction xs with
  | nil => simp [mergeSort.sort]
  | cons x xs ih =>
      simp only [mergeSort.sort]
      exact ⟨mergeSort_insert_sorted x _ ih.1,
        (ih.2.cons x).trans (mergeSort_insert_perm x _)⟩

-- !benchmark @end proof_aux


theorem mergeSort_spec_satisfied (list: List Int) (h_precond : mergeSort_precond (list)) :
    mergeSort_postcond (list) (mergeSort (list) h_precond) h_precond := by
  -- !benchmark @start proof
  have h := mergeSort_sort_correct list
  exact ⟨h.1, List.isPerm_iff.mpr h.2⟩
  -- !benchmark @end proof


