-- !benchmark @start import type=solution

-- !benchmark @end import

-- !benchmark @start solution_aux

-- !benchmark @end solution_aux

-- !benchmark @start precond_aux

-- !benchmark @end precond_aux
@[reducible, simp]
def minimumRightShifts_precond (nums : List Int) : Prop :=
  -- !benchmark @start precond
  List.Nodup nums
  -- !benchmark @end precond


-- !benchmark @start code_aux

-- !benchmark @end code_aux


def minimumRightShifts (nums : List Int) (h_precond : minimumRightShifts_precond (nums)) : Int :=
  -- !benchmark @start code
  let n := nums.length
  -- base cases: empty or single element list is already sorted
  if n <= 1 then 0 else

  -- local helper function to check if a list is sorted in ascending order
  let rec isSortedAux (l : List Int) : Bool :=
    match l with
    | [] => true       -- empty list is sorted
    | [_] => true      -- single element list is sorted
    | x :: y :: xs => if x <= y then isSortedAux (y :: xs) else false -- check pairwise

  -- check if the input list is already sorted
  if isSortedAux nums then 0 else

  -- local helper function to perform a single right shift
  -- assume the list `l` is non-empty based on the initial n > 1 check
  let rightShiftOnce (l : List Int) : List Int :=
     match l.reverse with
     | [] => [] -- should not happen for n > 1
     | last :: revInit => last :: revInit.reverse -- `last` is the original last element

  -- recursive function to check subsequent shifts
  -- `shifts_count` is the number of shifts already performed to get `current_list`
  -- we are checking if `current_list` is sorted
  let rec checkShifts (shifts_count : Nat) (current_list : List Int) : Int :=
    -- base case: stop recursion if we've checked n-1 shifts (count goes from 1 to n)
    -- the original list (0 shifts) has already been checked
    if shifts_count >= n then -1
    else
      -- check if the current state is sorted
      if isSortedAux current_list then
        (shifts_count : Int) -- found it after 'shifts_count' shifts
      else
        -- recursion: increment shift count, apply next shift
        checkShifts (shifts_count + 1) (rightShiftOnce current_list)
  -- specify the decreasing measure for the termination checker: n - shifts_count
  termination_by n - shifts_count

  -- start the checking process by performing the first shift and checking subsequent states
  -- the initial list (0 shifts) hass already been checked and is not sorted
  checkShifts 1 (rightShiftOnce nums) -- start checking from the state after 1 shift
  -- !benchmark @end code


-- !benchmark @start postcond_aux

-- !benchmark @end postcond_aux


@[reducible, simp]
def minimumRightShifts_postcond (nums : List Int) (result: Int) (h_precond : minimumRightShifts_precond (nums)) : Prop :=
  -- !benchmark @start postcond
  let n := nums.length

  let isSorted (l : List Int) := List.Pairwise (· ≤ ·) l
  let rightShift (k : Nat) (l : List Int) := l.rotateRight k

  -- specification logic based on the result value
  if n <= 1 then result = 0 else -- specification for base cases

  -- case 1: a non-negative result means a solution was found
  (result ≥ 0 ∧
   -- result corresponds to a valid shift count result < n
   result < n ∧
   -- applying result shifts results in a sorted list
   isSorted (rightShift result.toNat nums) ∧
   -- result is the minimum such non-negative shift count
   (List.range result.toNat |>.all (fun j => ¬ isSorted (rightShift j nums)))
  ) ∨

  -- case 2: result is -1 means no solution exists within n shifts
  (result = -1 ∧
   -- for all possible shift counts k from 0 to n-1, the resulting list is not sorted
   (List.range n |>.all (fun k => ¬ isSorted (rightShift k nums)))
  )
  -- !benchmark @end postcond


-- !benchmark @start proof_aux

private theorem v53_sorted (l : List Int) :
    minimumRightShifts.isSortedAux l = true ↔ List.Pairwise (· ≤ ·) l := by
  induction l with
  | nil => simp [minimumRightShifts.isSortedAux]
  | cons x xs ih =>
    cases xs with
    | nil => simp [minimumRightShifts.isSortedAux]
    | cons y ys =>
      rw [minimumRightShifts.isSortedAux]
      by_cases hxy : x ≤ y
      · simp only [hxy, ↓reduceIte, ih]
        constructor
        · intro h
          apply List.pairwise_cons.mpr
          refine ⟨?_, h⟩
          intro z hz
          rcases List.mem_cons.mp hz with rfl | hz
          · exact hxy
          · exact Int.le_trans hxy ((List.pairwise_cons.mp h).1 z hz)
        · exact fun h => (List.pairwise_cons.mp h).2
      · simp only [hxy, ↓reduceIte, Bool.false_eq_true, false_iff]
        intro h
        exact hxy ((List.pairwise_cons.mp h).1 y (by simp))

private def v53_shift (l : List Int) : List Int :=
  match l.reverse with
  | [] => []
  | x :: xs => x :: xs.reverse

private theorem v53_shift_append (l : List Int) (x : Int) :
    v53_shift (l ++ [x]) = x :: l := by
  simp [v53_shift, List.reverse_append]

private theorem v53_rotate_next (l : List Int) (k : Nat)
    (hn : ¬ l.length ≤ 1) (hk : k + 1 < l.length) :
    v53_shift (l.rotateRight k) = l.rotateRight (k + 1) := by
  have hk0 : k < l.length := by omega
  simp only [List.rotateRight, hn, ↓reduceIte, Nat.mod_eq_of_lt hk0,
    Nat.mod_eq_of_lt hk]
  let t := l.length - (k + 1)
  have ht : t < l.length := by dsimp [t]; omega
  have he : l.length - k = t + 1 := by dsimp [t]; omega
  rw [he, List.take_succ_eq_append_getElem ht, ← List.append_assoc,
    v53_shift_append, List.drop_eq_getElem_cons ht]
  rfl

private def v53_result (nums : List Int) (r : Int) : Prop :=
  (0 ≤ r ∧ r < nums.length ∧ List.Pairwise (· ≤ ·) (nums.rotateRight r.toNat) ∧
    ∀ j < r.toNat, ¬ List.Pairwise (· ≤ ·) (nums.rotateRight j)) ∨
  (r = -1 ∧ ∀ j < nums.length, ¬ List.Pairwise (· ≤ ·) (nums.rotateRight j))

private theorem v53_search (nums : List Int) (hn : ¬ nums.length ≤ 1)
    (k : Nat) (l : List Int)
    (hcur : k < nums.length → l = nums.rotateRight k)
    (hprev : ∀ j < k, ¬ List.Pairwise (· ≤ ·) (nums.rotateRight j)) :
    v53_result nums (minimumRightShifts.checkShifts nums.length v53_shift k l) := by
  rw [minimumRightShifts.checkShifts]
  split
  · rename_i hend
    exact Or.inr ⟨rfl, fun j hj => hprev j (by omega)⟩
  · rename_i hcontinue
    have hk : k < nums.length := by omega
    split
    · rename_i hs
      apply Or.inl
      refine ⟨by omega, by omega, ?_, ?_⟩
      · simpa only [Int.toNat_natCast, ← hcur hk] using (v53_sorted l).mp hs
      · simpa only [Int.toNat_natCast] using hprev
    · rename_i hs
      have hnot : ¬ List.Pairwise (· ≤ ·) (nums.rotateRight k) := by
        rw [← hcur hk]
        exact fun h => hs ((v53_sorted l).mpr h)
      apply v53_search nums hn (k + 1) (v53_shift l)
      · intro hk1
        rw [hcur hk]
        exact v53_rotate_next nums k hn hk1
      · intro j hj
        by_cases hjk : j < k
        · exact hprev j hjk
        · have he : j = k := by omega
          simpa only [he] using hnot
termination_by nums.length - k

@[simp] private theorem v53_forall_lt_succ (n : Nat) (P : Nat → Prop) :
    (∀ j, j < Nat.succ n → P j) ↔ (∀ j, j < n → P j) ∧ P n := by
  constructor
  · intro h
    exact ⟨fun j hj => h j (by omega), h n (by omega)⟩
  · rintro ⟨h, hn⟩ j hj
    by_cases hlt : j < n
    · exact h j hlt
    · have he : j = n := by omega
      exact he ▸ hn

@[simp] private theorem v53_rotate_eval (l : List Int) (k : Nat) :
    l.rotateRight k =
      if l.length ≤ 1 then l
      else l.drop (l.length - k % l.length) ++ l.take (l.length - k % l.length) := rfl

-- !benchmark @end proof_aux


theorem minimumRightShifts_spec_satisfied (nums: List Int) (h_precond : minimumRightShifts_precond (nums)) :
    minimumRightShifts_postcond (nums) (minimumRightShifts (nums) h_precond) h_precond := by
  -- !benchmark @start proof
  unfold minimumRightShifts_postcond
  by_cases hn : nums.length ≤ 1
  · simp only [hn, ↓reduceIte, minimumRightShifts]
  · simp only [hn, ↓reduceIte]
    have hr : v53_result nums (minimumRightShifts nums h_precond) := by
      unfold minimumRightShifts
      simp only [hn, ↓reduceIte]
      split
      · rename_i hs
        apply Or.inl
        refine ⟨by omega, by omega, ?_, ?_⟩
        · simpa only [Int.toNat_zero, List.rotateRight_zero] using (v53_sorted nums).mp hs
        · intro j hj
          simp only [Int.toNat_zero] at hj
          omega
      · rename_i hs
        apply v53_search nums hn 1 (v53_shift nums)
        · intro hk
          simpa only [List.rotateRight_zero] using v53_rotate_next nums 0 hn hk
        · intro j hj
          have hj0 : j = 0 := by omega
          simp only [hj0, List.rotateRight_zero]
          exact fun h => hs ((v53_sorted nums).mpr h)
    simpa only [v53_result, List.all_eq_true, List.mem_range, decide_eq_true_eq] using hr
  -- !benchmark @end proof


