-- !benchmark @start import type=solution

-- !benchmark @end import

-- !benchmark @start solution_aux
def isEven (n : Int) : Bool :=
  n % 2 = 0
-- !benchmark @end solution_aux

-- !benchmark @start precond_aux

-- !benchmark @end precond_aux
@[reducible, simp]
def FindEvenNumbers_precond (arr : Array Int) : Prop :=
  -- !benchmark @start precond
  True
  -- !benchmark @end precond


-- !benchmark @start code_aux

-- !benchmark @end code_aux


def FindEvenNumbers (arr : Array Int) (h_precond : FindEvenNumbers_precond (arr)) : Array Int :=
  -- !benchmark @start code
  let rec loop (i : Nat) (acc : Array Int) : Array Int :=
    if i < arr.size then
      if isEven (arr.getD i 0) then
        loop (i + 1) (acc.push (arr.getD i 0))
      else
        loop (i + 1) acc
    else
      acc
  loop 0 (Array.mkEmpty 0)
  -- !benchmark @end code


-- !benchmark @start postcond_aux

-- !benchmark @end postcond_aux


@[reducible, simp]
def FindEvenNumbers_postcond (arr : Array Int) (result: Array Int) (h_precond : FindEvenNumbers_precond (arr)) :=
  -- !benchmark @start postcond
  result.all (fun x => isEven x) ∧
  result.toList.Sublist arr.toList ∧
  result.size = arr.toList.countP isEven
  -- !benchmark @end postcond


-- !benchmark @start proof_aux
theorem FindEvenNumbers_loop_toList (arr : Array Int) (i : Nat) (acc : Array Int) :
    (FindEvenNumbers.loop arr i acc).toList = acc.toList ++ (arr.toList.drop i).filter (fun x => isEven x) := by
  induction h : arr.size - i generalizing i acc with
  | zero =>
    unfold FindEvenNumbers.loop
    have : ¬ i < arr.size := by omega
    have hd : arr.toList.drop i = [] := by
      apply List.drop_eq_nil_of_le
      simp; omega
    simp [this, hd]
  | succ n ih =>
    unfold FindEvenNumbers.loop
    have hi : i < arr.size := by omega
    have hd : arr.toList.drop i = arr[i] :: arr.toList.drop (i + 1) := by
      rw [List.drop_eq_getElem_cons (by simpa using hi)]
      simp
    have hg : arr.getD i 0 = arr[i] := by
      simp [Array.getD, hi]
    rw [if_pos hi, hg, hd]
    by_cases he : isEven arr[i] = true
    · rw [if_pos he, ih (i + 1) _ (by omega)]
      simp [List.filter_cons, he]
    · rw [if_neg he, ih (i + 1) _ (by omega)]
      simp [List.filter_cons, he]

attribute [simp] isEven

-- !benchmark @end proof_aux


theorem FindEvenNumbers_spec_satisfied (arr: Array Int) (h_precond : FindEvenNumbers_precond (arr)) :
    FindEvenNumbers_postcond (arr) (FindEvenNumbers (arr) h_precond) h_precond := by
  -- !benchmark @start proof
  have key := FindEvenNumbers_loop_toList arr 0 (Array.mkEmpty 0)
  simp only [List.drop_zero] at key
  have hl : (FindEvenNumbers arr h_precond).toList = arr.toList.filter (fun x => isEven x) := by
    unfold FindEvenNumbers
    rw [key]
    simp
  refine ⟨?_, ?_, ?_⟩
  · rw [Array.all_eq_true_iff_forall_mem]
    intro x hx
    rw [← Array.mem_toList_iff, hl, List.mem_filter] at hx
    exact hx.2
  · rw [hl]
    exact List.filter_sublist
  · rw [← Array.length_toList, hl, List.countP_eq_length_filter]
  -- !benchmark @end proof
